# Céu e clima

## De onde vem

O céu é o plugin **Ultra Dynamic Sky**, com alguns ajustes trocados. Cada objeto se apoia no seguinte:

- Céu: `BP_CourseSky` → `BP_Sky` → `Ultra_Dynamic_Sky`
- Clima: `BP_CourseWeather` → `BP_Weather` → `Ultra_Dynamic_Weather`

A documentação do próprio plugin explica cada ajuste.

## Valores que lemos

Os principais. [`sky.csv`](../map/data/sky.csv) tem todos.

| Ajuste | Valor | Definido em |
|---|---|---|
| Time of Day (horário) | 1950 (19h50) | `BP_Sky` |
| Night Brightness (brilho da noite) | 3,0 | `BP_Sky` |
| Moon Light Intensity (força da lua) | 10,0 | `BP_Sky` |
| Moon Light Color (cor da lua) | (0,1; 0,1; 0,1) | `BP_Sky` |
| Moon Glow Intensity (halo da lua) | 0,03 | `BP_Sky` |
| Stars Intensity (estrelas) | 1,0 | `BP_Sky` |
| Stars Speed, Twinkle Speed | 0 (estrelas paradas) | `BP_Sky` |
| Sun Light Intensity (força do sol) | 30.000, depois 130.000 | `BP_Sky`, depois `BP_CourseSky` |
| Moon Texture Intensity (Day) | 0,6 | `BP_CourseSky` |
| Sky Light Color Multiplier (Dawn/Dusk) | (5; 5; 5) | `BP_CourseSky` |
| Cloud Coverage (nuvens) | 1,14 | O mapa |
| Fog (névoa) | 0,79 | O mapa |
| Moon Phase (fase da lua) | 29,05 (quase lua nova) | O mapa |

Quando dois objetos definem a mesma coisa, vale o último. São os valores iniciais: o jogo pode mudá-los enquanto roda, por exemplo conforme o horário ou o clima.

## Clima

As predefinições do plugin estão nos arquivos: limpo, parcialmente nublado, nublado, encoberto, neblina, chuva, tempestade e neve. **Não confirmamos quais o jogo usa de verdade.** O `BP_CourseWeather` tem ligado o ajuste "Begin Play Weather is Random" (clima sorteado no início).

## Exposição e pós-processamento

O ajuste de claridade usa uma curva, `Curve_ExposureCompensation`, e há um efeito de pós-processamento chamado `PPMI_NDGrad`. O `DT_SkyWeatherScalability` tem cinco níveis de qualidade do céu. Não deciframos os valores desses três.

A exposição importa para refazer o mapa. As lâmpadas chegam a dezenas de milhares de candelas, então com exposição fixa a imagem fica preta ou estourada. Ligue a exposição automática, ou ajuste por área: os túneis precisam de bem menos que a pista aberta.
