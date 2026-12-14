# Renderingsstrategi – hybridbelysning (2026-12-14)

Status: tekniskt underbyggt förslag, inte visuellt godkänd implementation.

## Mål
Fotorealistisk, helt virtuell 3D-miljö med fri förflyttning i Safari på iPhone 17 Pro, levererad via GitHub Pages. LightMix är visuell referens. Inga nya egenbyggda grafikmotorer. Befintliga versioner bevaras.

## Empiri
- WebGPU Metaballs och Three.js Spotlight är användarens funktionella referenser.
- LightMix är användarens visuella referens (förberäknat panorama, inte fri förflyttning).
- AMASO fungerar på telefonen men ljuset underkändes.
- WebGL-path tracing på importerad White Room gav kraftigt brus vid 128 sampel.
- WebGPU/OIDN/FSR-provet rapporterade bearbetning men visade ingen bild; det är inte ett godkänt resultat.
- Native Safari model/teater-provet har inget redovisat acceptansresultat.

## Verifierat i Three.js r187
- LightMapper.js bakar diffus irradians i linjär färgrymd till en UV1-atlas. Direktljus är valfritt; standard är indirekt ljus. AO, albedo och exponering ska inte bakas in i irradiansen. Undvik dubbelräkning av ljus.
- Officiellt lightmap-exempel kombinerar bakad GI (LightProbeGrid eller VXGI) med en dynamisk punktljuskälla. Det är en liten Cornell-box, inte en fotorealistisk möblerad miljö.
- Sponza-exemplet demonstrerar positionsberoende indirekt ljus, dynamiskt solljus och skuggor på importerad arkitektur. Originalets navigation är huvudsakligen desktop.
- Ljusberäkning på GPU:n är inte bevis för direkt användning av A19 Pros särskilda ray tracing-enheter.

## Produktionsflöde
1. Professionell importerad interiör, korrekta PBR-material, UV0 för material och unik UV1 för ljus.
2. Baka indirekta bidrag separat för ett fast dagsljusläge och en fast lampa. Behåll linjära HDR-ljuskartor som separata tillgångar. Originalets geometri och material sparas separat.
3. Vid körning blandas kartorna linjärt: E_indirekt = w_dag * E_dag + w_lampa * E_lampa. Direktljus, skuggor och spekulära reflexer beräknas separat. Ingen dubbelräkning. Ändrad intensitet kan skalas linjärt; ändrad solriktning kräver nya bakade tillstånd eller annan GI-metod.
4. Safari WebGPU för visning och fri kamera. Ingen path tracing per bildruta som krav. Ingen WebGL-fallback i första verifieringsprovet.
5. Jämför samma scen och kamera mot fotorealistisk offline-rendering. Testa både ljus och rörelse på iPhone innan huset byggs.

## Nästa kvalitetsgrind
En liten möblerad interiör med två ljusgrupper, fri rörelse, ljus av/på och synlig indirekt ljusrespons, stabil bild utan sampelbrus. Preliminärt 30 FPS under rörelse. Visuell acceptans av användaren; inte enbart ett numeriskt mätvärde.

## Källor
- https://github.com/mrdoob/three.js/blob/r187/examples/webgpu_lightmap_baking.html
- https://github.com/mrdoob/three.js/blob/r187/examples/jsm/lighting/LightMapper.js
- https://github.com/mrdoob/three.js/blob/r187/examples/webgpu_lightprobes_sponza.html
- https://threejs.org/examples/webgpu_lightprobes_sponza.html
- https://threejs.org/examples/webgpu_lights_spotlight.html
- https://webgpu.github.io/webgpu-samples/?sample=metaballs
- https://bedroomdemo.arnfield.cloud
- https://github.com/0beqz/lightmap_interior_test (exempel på redan bakad interiör, inte WebGPU-verifierad)

## Blockerare
Den lokala miljön saknar nätåtkomst till modellfiler samt verifierad GPU/Blender-produktion. Nästa egen scen får inte påstås vara klar förrän ljuskartorna faktiskt har producerats och renderingen inspekterats. Ingen ny prototypkod tillagd i denna etapp.
