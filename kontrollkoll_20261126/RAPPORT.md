# Kontrollkoll: lila kontrollringar i map/maps

Datum: 2026-11-26. Källa: alla 189 PDF:er i `solutions_10mila/map/maps` (D 53, H 90, U 46). Genrep-mapparna är inte med. Källfilerna har bara lästs, inget är ändrat.

## Resultat

**Ingen kontroll är förskjuten.** Varje kontrollkod ligger på samma punkt på alla banor och gafflingar där den förekommer.

| Klass | Kartor | Kontrollkoder | Ringar jämförda | Största avvikelse på papperet |
|---|---|---|---|---|
| D | 53 | 78 | 922 | 0,002 mm |
| H | 90 | 113 | 1 936 | 0,003 mm |
| D och H tillsammans | 143 | 166 | 2 858 | 0,004 mm |
| U | 46 | 29 | 586 | 0,000 mm |

0,004 mm på papperet motsvarar 4 cm i terrängen vid 1:10 000, alltså avrundningsbrus i PDF-exporten och inte en flyttad ring. Gränsen för att flagga en avvikelse är satt till 0,035 mm, och ingen kontroll kom i närheten av den.

Övriga kontroller:

- Ingen kontrollkod förekommer på två olika platser.
- Inga två olika koder ligger på samma plats (närmare än 2 mm).
- Alla ringar har samma storlek: 7,5 mm diameter i D och H, 10 mm i U.
- Varje karta har en obruten följd av kontroller (1, 2, 3 och så vidare), och varje lila ring har en etikett.

## Att observera: två olika kartutsnitt i D och H

18 kartor är tryckta med kartbilden flyttad **25,3 mm åt vänster och 1,1 mm nedåt** på arket jämfört med de övriga:

- D301
- H401
- H901 till H908
- H1001 till H1008

Det här är ett annat utskriftsfönster för hela kartan, inte en flyttad kontroll. Sjön Illern och alla kontroller ligger lika mycket förskjutna. När den förskjutningen räknas bort ligger kontrollerna på exakt samma ställe som på de andra kartorna. Det är förmodligen avsiktligt för de långa sträckorna, men det kan vara värt att veta inför tryck.

## Så gick kontrollen till

1. **Svart tryck:** klass, sträcka och gaffling lästes med OCR från rubriken i kontrollbeskrivningen (till exempel "H101") och jämfördes med filnamnet. Skalan lästes också: 1:10 000 för D och H, 1:7 500 för U.
2. **Lila tryck:** de lila ringarna lästes direkt ur vektorgrafiken i PDF:en, inte från en bild. Ringar som OCAD har brutit upp vid kartdetaljer passades ihop till en hel cirkel. Mittpunkten fick en noggrannhet på cirka 0,01 mm.
3. **Etiketter:** de lila "ordning-kod"-etiketterna (till exempel "7-174") lästes från glyfernas form och kopplades till rätt ring med en global matchning.
4. **Jämförelse:** varje kod jämfördes mellan alla kartor i klassen, och D och H jämfördes även tillsammans eftersom de delar karta och kontroller. Kartutsnittet registrerades mot sjön Illern, så att en förskjuten kartbild inte syns som en flyttad kontroll.

U trycks i annan skala och på annat ark, så U jämfördes bara inom U.

Start, mål och kontrollernas linjer ingår inte i kontrollen.

## Filer

- `overlay_maps_D.pdf`, `overlay_maps_H.pdf`, `overlay_maps_U.pdf`, `overlay_maps_DH.pdf`: sida 1 visar alla banor i klassen, sedan kommer en sida per sträcka. Varje sida visar bara lila ringar, 0,25 pt tunna, med koden bredvid. En ring som har flyttats syns som en dubbelring. Röd markering används för avvikelser, men det finns inga.
- `overlay_maps_*.png`: sida 1 av motsvarande PDF i 200 dpi.
- `kontroller_alla.csv`: en rad per ring med grupp, kod, karta, ordning, x/y i mm från arkets övre vänstra hörn (i det gemensamma kartutsnittet) och avvikelsen från medianen.
- `controls.json`, `summary.json`: rådata.
- `scripts/`: `extract.py` → `analyze.py` → `compare.py`, så att kontrollen kan köras om efter ändringar i banorna.
