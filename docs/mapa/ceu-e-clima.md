# Céu e clima

**O jogo se passa só à noite.** Toda corrida começa às **23h**, e o relógio não anda. As imagens de dia destas páginas vêm do nosso visualizador, só para mostrar melhor o cenário.

## De onde vem

O céu é o plugin **Ultra Dynamic Sky**, com alguns ajustes trocados. Cada objeto se apoia no seguinte:

- Céu: `BP_CourseSky` → `BP_Sky` → `Ultra_Dynamic_Sky`
- Clima: `BP_CourseWeather` → `BP_Weather` → `Ultra_Dynamic_Weather`

A documentação do próprio plugin explica cada ajuste.

## Valores que lemos

Os principais. [`sky.csv`](../map/data/sky.csv) tem todos.

| Ajuste | Valor | Definido em |
|---|---|---|
| Time of Day (horário) | 1950 (19h30: os dois últimos dígitos são centésimos de hora). Nas corridas, trocado por 23h | `BP_Sky` |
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
| Moon Phase (fase da lua) | 29,05. Não vale nas corridas: a lua segue a data | O mapa |
| Rayleigh Scattering Color (Night) (cor do céu à noite) | (0,035; 0,064; 0,135) | `BP_CourseSky` |
| Night Sky Glow (claridade do céu) | 0 | `BP_CourseSky` |
| Use Volumetric Fog, Fog Noise Intensity (névoa com volume) | Ligada, 0,8 | `BP_Sky` |
| Lens Flare Strength (reflexo do sol na lente) | 0,5 | `BP_Sky` |
| Lugar e data | 35,68° N, 139,69° L (Tóquio), 22 de setembro de 2010. A data é trocada nas corridas | `BP_Sky` |

Quando dois objetos definem a mesma coisa, vale o último. Estes são os valores gravados no céu. No início da corrida, o jogo troca a hora, a data e o clima, como explicado abaixo.

## Hora e data das corridas

O `BP_RaceGameMode` define as duas no início de cada corrida. A hora é sempre 23h. A data sai de uma lista de 12 noites de 2025, e o dia do jogo escolhe uma (número do dia, resto da divisão por 12):

17/jan, 15/fev, 16/mar, 14/abr, 5/mai, 8/jun, 11/jul, 13/ago, 12/set, 3/out, 1/nov, 29/dez.

O céu coloca a lua na posição real daquela data (`Simulate Real Moon`). As 12 noites ficam a no máximo cerca de uma semana da lua cheia, então a lua aparece sempre com metade iluminada ou mais.

## Clima

**Não achamos sinal de chuva no jogo.** O plugin sabe fazer chuva, tempestade e neve, mas o jogo desligou essas partes no `BP_Weather`: partículas de chuva e neve, gotas, raios, poeira, névoa de vento e sons de clima. A fórmula do asfalto também não tem água, apesar do nome: veja [Pistas](pistas.md). E ninguém aqui viu chover jogando.

O clima é sorteado uma vez por dia do jogo, entre três tipos, e não muda durante a corrida:

| Clima | Chance | Nuvens (Cloud Coverage) | Névoa (Fog) | Vento |
|---|---|---|---|---|
| `Partly_Cloudy` (parcialmente nublado) | 40% | 3,8 | 1 | 2 |
| `Clear_Skies` (céu limpo) | 30% | 0 | 0 | 2 |
| `Cloudy` (nublado) | 30% | 5 | 1 | 2,5 |

Chuva e neve são 0 nos três. O sorteio do próprio plugin, por estação do ano, não é usado nas corridas.

## Exposição e pós-processamento

**Exposição automática.** A câmera se adapta a cenas de 0 a 15 EV (`Exposure Brightness Range`). Além disso, a `Curve_ExposureCompensation` mantém escuros os lugares escuros, em vez de deixar a câmera clareá-los até parecerem dia. Ela tem dois pontos, ligados por uma curva suave:

| Claridade média da cena | Correção | Efeito na imagem |
|---|---|---|
| 0 EV ou menos | −2 EV | 4 vezes mais escura |
| 1 EV | −1,69 EV | 3,2 vezes mais escura |
| 2 EV | −1,00 EV | 2 vezes mais escura |
| 3 EV | −0,31 EV | 1,24 vez mais escura |
| 4 EV ou mais | 0 | Não muda |

**Topo da tela mais escuro.** O `PPMI_NDGrad` funciona como o filtro degradê que fotógrafos põem na frente da lente. Lemos a fórmula no shader compilado do jogo:

```
t = min(y / GradientEnd, 1)                      y vai de 0 (topo da tela) a 1 (base)
cor = cor * (1 + (1 - t)^GradientCurve * (2^EV - 1))
```

| Valor | No jogo | Padrão do mestre |
|---|---|---|
| `EV` | −5 | −2 |
| `GradientEnd` | 0,2 | 0,8 |
| `GradientCurve` | 1 | 2 |

Ou seja: a borda de cima fica com 1/32 da luz, 10% abaixo fica com cerca de metade, e a partir de 20% nada muda. Ele acompanha a tela, não o céu: também escurece o teto de um túnel. **Ele nunca é desligado.** O objeto do céu o cria com força total (peso 1), na pista, nos seis estacionamentos e na garagem. Procuramos em cerca de 6.000 arquivos do jogo, com todos os blueprints e menus, e no executável: nada mais mexe nele. O modo foto só soma efeitos próprios por cima.

**Outros ajustes** que o jogo liga na pista:

| Ajuste | Valor |
|---|---|
| Bloom (brilho em volta das luzes) | Convolução, força 0,75 |
| Curva de filme | Slope 1,2, toe 0,3, shoulder 0,7 |
| Franja colorida nas bordas (`SceneFringeIntensity`) | 0,2 |
| Desfoque de movimento | 0,2, no máximo 5% da tela |
| Velocidade da exposição | 3 para clarear, 1 para escurecer |
| Exposição local | Claros 0,8, sombras 0,7 |
| Lumen (reflexos e luz rebatida) | Alcance de 20.000 cm, qualidade final 2 |

O mapa tem ainda 33 zonas (`PostProcessVolume`), todas iguais. Elas deixam a luz do céu entrar em lugares cobertos (`LumenSkylightLeaking` 1), com transição de 10 m.

**Níveis de qualidade.** O `DT_SkyWeatherScalability` só diz quais objetos de céu e de clima criar em cada nível, de 0 a 4. **Os cinco níveis usam os mesmos**: `BP_CourseSky` e `BP_CourseWeather`. As versões da tabela para a garagem e a loja também repetem um único par em todos os níveis. Uma diferença que achamos está no `BP_Sky`: no nível 2, o ajuste `Sky Mode Scalability Map` escolhe "2D Dynamic Clouds" (nuvens 2D em movimento).

A exposição importa para refazer o mapa. As lâmpadas chegam a dezenas de milhares de candelas, então com exposição fixa a imagem fica preta ou estourada. Ligue a exposição automática, ou ajuste por área: os túneis precisam de bem menos que a pista aberta.
