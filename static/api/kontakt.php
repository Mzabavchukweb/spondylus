<?php
declare(strict_types=1);

/**
 * Formularz kontaktowy spondylus.pl: wiadomość na doktor@spondylus.pl.
 *
 * Odpowiedź: JSON dla main.js (nagłówek Accept: application/json); bez JavaScriptu przekierowanie 303
 * na stronę z potwierdzeniem albo z informacją o błędzie.
 * Ochrona: tylko POST z tej strony (Origin/Referer), ukryte pole „www” na boty, pola wyboru z listy dozwolonych
 * wartości, brak znaków nowej linii w nagłówkach, limit wiadomości z jednego adresu IP.
 */

require __DIR__ . '/konfiguracja.php';  // ODBIORCA, TELEFON, PLACOWKI, TEMATY (generuje build.py)

const NADAWCA = 'formularz@spondylus.pl';
const DOZWOLONE_HOSTY = ['spondylus.pl', 'www.spondylus.pl'];
const LIMIT_NA_GODZINE = 5;
const KATALOG_LIMITOW = __DIR__ . '/.limity';

header('X-Robots-Tag: noindex');

function chceJson(): bool
{
    return strpos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false;
}

function odpowiedz(bool $ok, string $blad = '', int $kod = 200): void
{
    if (!chceJson()) {
        header('Location: ' . ($ok ? '/kontakt/wyslano/' : '/kontakt/nie-wyslano/'), true, 303);
        exit;
    }
    http_response_code($kod);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode(['ok' => $ok, 'blad' => $blad], JSON_UNESCAPED_UNICODE);
    exit;
}

function zTejStrony(): bool
{
    $zrodlo = $_SERVER['HTTP_ORIGIN'] ?? $_SERVER['HTTP_REFERER'] ?? '';
    return in_array(parse_url($zrodlo, PHP_URL_HOST), DOZWOLONE_HOSTY, true);
}

function pole(string $nazwa, int $max): string
{
    $wartosc = $_POST[$nazwa] ?? '';
    if (!is_string($wartosc)) {
        return '';  // tablica zamiast tekstu (name="pole[]"): traktujemy jak puste pole
    }
    $wartosc = str_replace(["\r", "\0"], '', trim($wartosc));
    return function_exists('mb_substr') ? mb_substr($wartosc, 0, $max, 'UTF-8') : substr($wartosc, 0, $max);
}

/** Limit wiadomości z jednego IP w oknie godziny; pliki w katalogu niedostępnym z sieci (.htaccess). */
function wPolimicie(string $ip): bool
{
    if (!is_dir(KATALOG_LIMITOW) && !mkdir(KATALOG_LIMITOW, 0700, true) && !is_dir(KATALOG_LIMITOW)) {
        error_log('kontakt.php: nie można utworzyć katalogu limitów');
        return true;  // bez limitu nie blokujemy pacjenta
    }
    $ochrona = KATALOG_LIMITOW . '/.htaccess';
    if (!is_file($ochrona)) {
        // Apache 2.4 i 2.2: katalog limitów niedostępny z sieci
        file_put_contents($ochrona, "<IfModule mod_authz_core.c>\nRequire all denied\n</IfModule>\n"
            . "<IfModule !mod_authz_core.c>\nOrder allow,deny\nDeny from all\n</IfModule>\n");
    }
    $teraz = time();
    if (random_int(1, 50) === 1) {  // sprzątanie starych wpisów
        foreach (glob(KATALOG_LIMITOW . '/*.txt') ?: [] as $stary) {
            if (filemtime($stary) < $teraz - 3600) {
                unlink($stary);
            }
        }
    }
    $uchwyt = fopen(KATALOG_LIMITOW . '/' . hash('sha256', $ip) . '.txt', 'c+');
    if ($uchwyt === false || !flock($uchwyt, LOCK_EX)) {  // odczyt i zapis pod jedną blokadą
        error_log('kontakt.php: brak dostępu do pliku limitu');
        return true;
    }
    $czasy = array_map('intval', array_filter(explode("\n", stream_get_contents($uchwyt))));
    $czasy = array_values(array_filter($czasy, static fn(int $t): bool => $t > $teraz - 3600));
    $dozwolone = count($czasy) < LIMIT_NA_GODZINE;
    if ($dozwolone) {
        $czasy[] = $teraz;
        ftruncate($uchwyt, 0);
        rewind($uchwyt);
        fwrite($uchwyt, implode("\n", $czasy));
    }
    flock($uchwyt, LOCK_UN);
    fclose($uchwyt);
    return $dozwolone;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    odpowiedz(false, 'Niedozwolona metoda', 405);
}
if (!zTejStrony()) {
    odpowiedz(false, 'Formularz można wysłać tylko ze strony spondylus.pl.', 403);
}
if (!empty($_POST['www'])) {
    odpowiedz(true);  // bot wypełnił ukryte pole: udajemy sukces, nic nie wysyłamy
}

$imie = pole('imie', 120);
$telefon = pole('tel', 40);
$email = pole('email', 160);
$placowka = pole('placowka', 80);
$temat = pole('temat', 80);
$wiadomosc = pole('wiadomosc', 5000);

if ($imie === '' || $telefon === '' || $wiadomosc === '') {
    odpowiedz(false, 'Uzupełnij imię, telefon i wiadomość.', 422);
}
if (($_POST['zgoda'] ?? '') !== 'tak') {
    odpowiedz(false, 'Potrzebna zgoda na przetwarzanie danych.', 422);
}
if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    odpowiedz(false, 'Nieprawidłowy adres e-mail.', 422);
}
if (!in_array($placowka, PLACOWKI, true) || !in_array($temat, TEMATY, true)) {
    odpowiedz(false, 'Wybierz placówkę i temat z listy.', 422);
}
if (preg_match('/\n/', $imie . $telefon)) {
    odpowiedz(false, 'Nieprawidłowe dane.', 422);  // bez wstrzykiwania nagłówków
}
if (!wPolimicie($_SERVER['REMOTE_ADDR'] ?? 'brak-adresu')) {
    odpowiedz(false, 'Za dużo wiadomości. Zadzwoń: ' . TELEFON . '.', 429);
}

$tresc = "Wiadomość z formularza kontaktowego spondylus.pl\n\n"
    . "Imię i nazwisko: $imie\nTelefon: $telefon\nE-mail: " . ($email ?: '(nie podano)') . "\n"
    . "Placówka: $placowka\nTemat: $temat\n\n$wiadomosc\n";
$naglowki = [
    'From: Spondylus formularz <' . NADAWCA . '>',
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: base64',  // długie wiersze wiadomości bez łamania limitu 998 znaków (RFC 5322)
];
if ($email !== '') {
    $naglowki[] = 'Reply-To: ' . $email;
}
$tytul = '=?UTF-8?B?' . base64_encode("Formularz: $temat ($placowka)") . '?=';

if (!mail(ODBIORCA, $tytul, chunk_split(base64_encode($tresc)), implode("\r\n", $naglowki), '-f' . NADAWCA)) {
    error_log('kontakt.php: mail() nie wysłał wiadomości z formularza');
    odpowiedz(false, 'Serwer nie wysłał wiadomości.', 500);
}
odpowiedz(true);
