# Skogby – första implementerade etapp

Den här leveransen är en **ny fristående prototyp** och ersätter inte tidigare filer.

## Syfte

Att verifiera om platskänslan kan etableras i en liten representativ miljö innan hela huset byggs:

- mörk träfasad
- altan med nivåskillnader
- tall- och enterräng
- alvarpräglad mark
- gotländskt kvällsljus
- mobilvänlig visning för Safari på iPhone 17 Pro

## Innehåll

- `skogby-prototype.html` – självständig HTML-prototyp

## Viktiga tekniska val i denna etapp

- **Ny fil i stället för omskrivning** för att bevara tidigare versioner.
- **WebGPU prioriteras** om Safari på iPhone 17 Pro tillåter det.
- **WebGL används som fallback** med samma sceninnehåll.
- **Ingen byggkedja krävs**; filen kan läggas direkt i ett GitHub Pages-repo.
- **Ingen extern modellimport ännu**; denna etapp verifierar scenstruktur och platskänsla.

## Nästa rekommenderade steg

1. Lägg filen i repot som separat sida, t.ex. `skogby-prototype.html`.
2. Testa visuellt på fysisk iPhone 17 Pro i Safari.
3. Bedöm särskilt:
   - känns terrängen rätt?
   - känns kvällsljuset rätt?
   - känns skalan på tallarna rimlig?
   - räcker prestandan?
4. Om svaret är ja: börja ersätta enklare geometri med riktiga modeller/material.
5. Om svaret är nej: justera först vegetation, ljus och deck/fasad innan hela huset byggs.

## Kända begränsningar

- Inte fotorealistisk ännu; detta är första implementationen av rätt riktning.
- Trädplacering och terräng är tolkade från foton och Lantmäteribilden, inte inmätta punkt för punkt.
- Koden publiceras separat via GitHub-anslutningen. Safari och visuell kvalitet är inte verifierade.
- Detta är en experimentell procedurmodell, inte ett godkänt fotorealistiskt produktionsflöde. WebGPU innebär inte Metal-ray-tracing. Inga referensfotografier eller exakta koordinater publiceras.