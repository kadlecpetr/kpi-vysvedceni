# KPI vysvědčení

Měsíční hodnocení KPI ve formě vysvědčení (známky 1–5) a z něj spočítaný kvartální bonus.

- **Web:** https://kadlecpetr.github.io/kpi-vysvedceni/
- Data (projekty, známky, slovní hodnocení) jsou v `data.enc`, zašifrovaná heslem
  (PBKDF2-SHA256 + AES-256-GCM). Bez hesla se z repa nedá nic přečíst.
- Podklady, které si uživatel píše během měsíce, se ukládají jen v jeho prohlížeči.

## Měsíční hodnocení (postup pro Aladina)

1. `python3 nastroje/sifra.py rozsifrovat` → `soukrome/data.json` (složka je v `.gitignore`).
2. Do `hodnoceni` přidat klíč měsíce `RRRR-MM`:
   ```json
   "RRRR-MM": {
     "datum": "RRRR-MM-DD",
     "shrnuti": "Slovní hodnocení celého měsíce…",
     "projekty": {
       "id-projektu": {"z": {"harmonogram": 1, "rozpocet": 2, "kvalita": 1, "akvizice": 1}, "k": "Komentář k projektu"}
     },
     "obecne": {"socialni": {"z": 2, "pocet": 11, "k": "komentář"}}
   }
   ```
   Kritérium, které se v daném měsíci hodnotit nedá (např. leasing před dokončením), se vynechá –
   jeho váha pak přejde na ostatní kritéria projektu.
3. Aktualizovat `upraveno`, pak `python3 nastroje/sifra.py zasifrovat`, commit a push.

Heslo čte skript z `KPI_HESLO` nebo z `~/kpi-vysvedceni-heslo.txt`.

## Výpočet bonusu

Kvartál = 3 měsíce od začátku období, výše bonusu je v zašifrovaných datech.
Známka → plnění: 1 = 100 %, 2 = 75 %, 3 = 50 %, 4 = 25 %, 5 = 0 %.
Projektová kritéria se dělí mezi projekty aktivní v kvartálu podle objemu rekonstrukce,
obecná kritéria (sociální sítě) jsou za celou práci. Částka = maximum × průměrné plnění za hodnocené měsíce.
