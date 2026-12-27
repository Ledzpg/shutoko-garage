# Como remontar o mapa

Como os dados estão organizados, como extrair os modelos da sua cópia do jogo e como colocar tudo no lugar. As tabelas, os programas e o [`roads.obj`](../map/roads.obj) têm nomes em inglês e ficam em [docs/map](../map/).

## Coordenadas

O jogo é feito na Unreal Engine 5. Tudo usa a mesma origem e os mesmos eixos:

- **+X é leste, +Y é sul e +Z é para cima.** O Y cresce para o sul, ao contrário do comum.
- **Cuidado com a unidade:** [`lines.csv`](../map/data/lines.csv) e [`routes.csv`](../map/data/routes.csv) estão em **metros**. [`placements.csv`](../map/data/placements.csv) e [`points.csv`](../map/data/points.csv) estão em **centímetros**, como na Unreal.
- Giros em graus: `pitch` (em torno de Y), `yaw` (em torno de Z) e `roll` (em torno de X), como o Rotator da Unreal.

O mapa tem cerca de 14 km de leste a oeste e 24 km de norte a sul.

Para programas em que o Y cresce para o norte, como o Blender:

```
x = x_cm / 100
y = -y_cm / 100
z = z_cm / 100
```

O giro também muda. A conta completa está na função `blender_matrix`, em [`rebuild_in_blender.py`](../map/scripts/rebuild_in_blender.py).

## Como funciona o traçado

Cada trecho tem **5 linhas paralelas**, numeradas de 0 a 4, da esquerda para a direita no sentido do trânsito. A linha 2 é a central, a 0 e a 4 são as de fora. Na maior parte da pista, as linhas 1 e 3 ficam a cerca de 3,5 m da central.

Todas as linhas de um trecho têm o mesmo número de pontos, com cerca de 5 m entre eles. O ponto 10 da linha 0 fica ao lado do ponto 10 da linha 4. Por isso, para criar a superfície, basta ligar os pontos de mesmo número. A diferença de altura entre as linhas 0 e 4 dá a inclinação lateral.

A coluna `next` de [`segments.csv`](../map/data/segments.csv) lista os trechos que começam a menos de 6 m do fim daquele. Quando há mais de um, a pista se divide. Essa ligação foi calculada por nós, não vem pronta do jogo.

O começo do nome diz a pista:

| Começo | Pista |
|---|---|
| `cS_`, `cU_` | C1, sentido interno e externo |
| `WE_`, `WW_` | Wangan, leste e oeste |
| `HN`, `HK` | Yokohane, norte e sul |
| `9N_`, `9K_` | Linha 9, norte e sul |
| `11N_`, `11K_` | Linha 11, norte e sul |
| `ON_` | Rampas de acesso |
| com `inPA` ou `outPA` | Entrada e saída dos estacionamentos (PA) |
| outros | Ligações entre pistas |

Em [`routes.csv`](../map/data/routes.csv), a curvatura é 1 ÷ raio: 0,01 é uma curva de 100 m de raio. Valor positivo é curva para a direita, e inclinação lateral positiva desce para a direita. Os trechos do Wangan e da Yokohane com raio de 15 a 50 m são emendas entre linhas, não curvas de verdade.

## Como funciona o cenário

No jogo, o mapa se chama `L_Shutoko_WP` e é dividido em 1.453 blocos, carregados conforme o carro anda. [`placements.csv`](../map/data/placements.csv) já junta todos.

Há dois tipos de peça:

- **Pistas, túneis, muros e quase todos os prédios (4.421 peças).** Posição e giro são zero e a escala é 1, porque o modelo já foi desenhado nas coordenadas finais. **Importe e não mova.** Se um modelo desses parecer "longe da origem", está certo.
- **Árvores, arbustos, veículos parados e outros repetidos (10.994 peças).** O modelo fica perto da origem e se repete muitas vezes. Use a posição, o giro e a escala de cada linha.

Um terceiro tipo está em uma tabela própria, [`object_pieces.csv`](../map/data/object_pieces.csv): 162 peças cujo modelo é definido dentro de um blueprint. A coluna `shown` diz quando cada uma aparece:

| `shown` | Peças | O que são |
|---|---|---|
| `always` (sempre) | 80 | Bloqueios com setas nas bifurcações, e dois radares |
| `only when driving the wrong way` (só na contramão) | 57 | Bloqueios de "volte". Piscam uma vez por segundo |
| `while the area beyond is closed` (enquanto a área adiante está fechada) | 25 | Bloqueios de obra na frente de áreas que você ainda não abriu |

O [`rebuild_in_blender.py`](../map/scripts/rebuild_in_blender.py) coloca as `always`. Para ver as outras, some o texto delas ao `SHOWN`, no início do arquivo.

O mapa tem ainda 60 peças gravadas como invisíveis, como auxiliares de efeitos e de colisão. Elas não estão na tabela. Outras 3, na pasta `Models/Course/Colli`, são paredes de **colisão**, que também não aparecem no jogo. Deixe-as de fora da cena: o [`rebuild_in_blender.py`](../map/scripts/rebuild_in_blender.py) já as pula.

Começo dos nomes, pelo que observamos: `SMsr_` pistas e estruturas, `SMsb_` prédios, `SMef_` luzes e efeitos, `SM_Tree` e `SM_Bush` plantas.

## Os estacionamentos (PA)

Cada estacionamento é um mapa pequeno, com a própria cópia dos arredores. [`parking_pieces.csv`](../map/data/parking_pieces.csv) traz as peças e [`parking_lights.csv`](../map/data/parking_lights.csv), as luzes:

| `area` | Peças | Modelos | Luzes | Coordenadas |
|---|---|---|---|---|
| `daikoku` | 766 | 287 | 425 | As mesmas da via expressa |
| `tatsumi` | 213 | 177 | 198 | As mesmas |
| `shibaura` | 207 | 185 | 118 | As mesmas |
| `heiwa` | 4.277 | 294 | 76 | As mesmas |
| `heiwaUP` | 395 | 266 | 143 | As mesmas |
| `hakozaki` | 106 | 21 | 142 | **Origem própria** |

A maior parte das peças de `heiwa` são cópias de grama e arbustos. Em Daikoku, 212 peças são carros parados e as rodas deles.

**Não carregue um estacionamento por cima da via expressa:** boa parte do cenário é igual nos dois e ficaria em dobro. Use `AREA = "daikoku"` no [`rebuild_in_blender.py`](../map/scripts/rebuild_in_blender.py), ou `--area daikoku` no [`render_preview.py`](../map/scripts/render_preview.py), para ver um deles sozinho.

Ficaram de fora: as pessoas, os carros que aparecem nas cenas, 35 manchas de sombra sob os carros de Daikoku, um cubo simples e dois caminhões gravados sem modelo.

![Estacionamento de Daikoku](../map/images/14-daikoku-parking-night.jpg)

## Como remontar o mapa

### Só as pistas

Importe [`roads.obj`](../map/roads.obj) no Blender com **Forward = Y** e **Up = Z**. Cada trecho vira um objeto com o próprio nome. O modelo é simples: não tem muros nem acostamento, e os trechos se sobrepõem onde as pistas se encontram.

### O cenário completo

1. **Extraia os modelos e as texturas**, como explica a próxima seção.
2. **Comece por um pedaço.** O script vem com o filtro `^SMsr_c1_00`, que pega um começo do C1.
3. **Abra [`rebuild_in_blender.py`](../map/scripts/rebuild_in_blender.py) no Blender**, ajuste as duas pastas no início e rode. No fim, ele lista os modelos que não encontrou.
4. **Confira com o traçado.** Importe também o [`roads.obj`](../map/roads.obj): a pista do cenário deve cair em cima dele. Se ficar espelhada, o Y não foi invertido. Se ficar 100 vezes maior ou menor, a unidade está trocada.
5. Troque o filtro por `""` para o mapa inteiro. São milhares de modelos, então pode ser melhor fazer uma área por vez.

### Na Unreal Engine

Use os números de [`placements.csv`](../map/data/placements.csv) sem converter: Location em centímetros, Rotation (Pitch, Yaw, Roll) e Scale.

## Como extrair os modelos e as texturas

O [`extract_models.py`](../map/scripts/extract_models.py) faz tudo: abre os arquivos do jogo, converte os 4.667 modelos do mapa para `.glb` (4.472 do cenário, 9 de bloqueios e radares e 186 usados só nos estacionamentos), mais 24 versões deles com [outros materiais](texturas-e-materiais.md#materiais-trocados-em-peças-específicas), e salva em `.png` as texturas que eles usam. Os arquivos do jogo só são lidos, nunca alterados.

### O que é preciso

| Item | Observações |
|---|---|
| O jogo instalado | Feche o jogo antes de começar |
| [Python 3](https://www.python.org/downloads/) | Testado com o 3.14 |
| numpy e Pillow | `pip install numpy pillow` |
| [retoc](https://github.com/trumank/retoc/releases) | Abre os arquivos da Unreal Engine 5. Testado com o 0.1.5. Coloque o `retoc.exe` na pasta `scripts` |
| `oo2core_9_win64.dll` | Biblioteca de descompressão Oodle. O retoc baixa sozinho. Se ele avisar que falta o Oodle, coloque uma cópia ao lado do `retoc.exe` |
| A chave AES do jogo | Os arquivos são criptografados. A chave **não está incluída**: cada um precisa obter a da própria cópia. É `0x` seguido de 64 dígitos hexadecimais. Salve em `scripts/aes.txt`, sem mais nada no arquivo, e não compartilhe esse arquivo |
| Espaço em disco | Cerca de 13 GB: 12 GB de arquivos do jogo, 600 MB de modelos e 650 MB de texturas |

### Como rodar

No PowerShell, dentro da pasta `scripts` (troque o caminho do jogo se o seu for outro):

```powershell
pip install numpy pillow
python extract_models.py --paks "C:\Program Files (x86)\Steam\steamapps\common\TokyoXtremeRacer\TokyoXtremeRacer\Content\Paks" --out "C:\shutoko-export"
```

Levou cerca de 2 minutos em um computador de 16 threads. O resultado:

| Pasta | O que tem |
|---|---|
| `models` | Os modelos em `.glb`, nas mesmas pastas do jogo (coluna `package` de [`models.csv`](../map/data/models.csv)) |
| `textures` | As texturas em `.png` |
| `game-files` | Os arquivos originais. Pode apagar no fim: só servem para converter de novo |

Mantenha `models` e `textures` lado a lado: os modelos procuram as imagens ali.

Opções úteis:

- `--only "^SMsr_c1_00"` converte só os modelos com esse começo de nome.
- `--skip-extract` converte de novo sem abrir os arquivos do jogo.
- `--workers 4` usa menos processos, se o computador ficar lento.

### O que sai

- **Modelos:** o nível de detalhe mais alto, normais, até dois canais de UV e um material por parte. Os `.glb` já estão em metros e com os eixos convertidos, então **não aplique neles a conversão de "Coordenadas"**. O [`rebuild_in_blender.py`](../map/scripts/rebuild_in_blender.py) espera exatamente isso.
- **Materiais:** cor, mapa de relevo e, onde existe, a textura de luz (`tex_emi`), que acende partes como janelas. Os materiais do jogo fazem bem mais do que isso (salas iluminadas dentro dos prédios, painéis animados, placas que refletem os faróis), então a aparência não fica idêntica. As fórmulas estão na página de cada assunto.
- **Outras texturas:** cada material do `.glb` guarda, em `extras`, o nome do material original e a lista de todas as texturas dele, inclusive as não usadas, como `tex_other`. Os originais estão em `game-files`.
- **Mapas de relevo** saem no padrão glTF/OpenGL: verde invertido e azul calculado. Para usar de novo na Unreal, inverta o verde.
- Brilhos de luz (`Mief_...`) e alguns materiais de cor lisa não têm textura e saem em cinza.

### Problemas

| O que acontece | O que fazer |
|---|---|
| `retoc failed` ou erro de criptografia | A chave está errada ou incompleta, ou uma atualização do jogo a mudou |
| Erro sobre Oodle | Coloque o `oo2core_9_win64.dll` ao lado do `retoc.exe` |
| `not in the game files` | Uma atualização pode ter movido ou removido o modelo |
| Linhas `FAILED` | Aquele arquivo não foi convertido; os outros são salvos |

## Ler as tabelas de novo

[`extract_map_data.py`](../map/scripts/extract_map_data.py) lê o mapa nos arquivos do jogo e grava todas as tabelas da pasta `data`. Use depois de uma atualização do jogo ou para ver como cada valor é lido. Rode antes o [`extract_models.py`](../map/scripts/extract_models.py), com a mesma pasta em `--out`:

```powershell
python extract_map_data.py --paks "C:\Program Files (x86)\Steam\steamapps\common\TokyoXtremeRacer\TokyoXtremeRacer\Content\Paks" --out "C:\shutoko-export"
```

As tabelas vão para `C:\shutoko-export\data`. Aqui levou cerca de um minuto. O modo como os valores são guardados está em [Formato dos arquivos](formato-dos-arquivos.md).

## Desenhar imagens sem programa 3D

[`render_preview.py`](../map/scripts/render_preview.py) fez as imagens destas páginas. Ele precisa dos modelos extraídos:

```powershell
pip install numba
python render_preview.py --export "C:\shutoko-export" --route "C1 inner" --point 200 saida.png
```

Use `--day` para luz do dia, `--list` para ver os percursos ou `--camera X Y Z --target X Y Z` para olhar de qualquer lugar, em metros. Some `--area tatsumi` à câmera para desenhar um estacionamento. Formas, texturas, posições e lâmpadas vêm do jogo. Janelas acesas, céu, névoa, água, exposição e brilho são aproximação nossa. Faltam sombras e reflexos. No jogo não existe dia: o `--day` serve só para ver o cenário.

## Pontos

[`points.csv`](../map/data/points.csv) traz luzes de poste e fachada (`BP_spLight`), de túnel (`BP_tnLight`) e baixas (`BP_btmLight`), 42 largadas (`BP_RaceStart`), 49 inícios de obstáculo (`BP_ObstacleStartPoint`) e bloqueios de faixa (`BP_stop...` e `BP_CBO_...`). Há também 8 inícios de congestionamento, um recurso que parece desligado no jogo.

Cor, força e alcance de cada luz estão em [`lights.csv`](../map/data/lights.csv), explicados em [Iluminação](iluminacao.md). Esse arquivo tem mais linhas, porque lista cada lâmpada, inclusive as avulsas.

## O que foi conferido e o que falta

Conferido:

- Três modelos de cenário e uma árvore foram abertos para comparar. As duas peças de pista caíram a cerca de 3 m das linhas do traçado, sem nenhum deslocamento, e a árvore está desenhada perto da origem.
- Os giros das luzes de túnel acompanham a direção da pista, o que confirma o sentido do `yaw`.
- A conta de conversão para o Blender foi testada com 500 giros sorteados.
- O [`extract_models.py`](../map/scripts/extract_models.py) foi rodado do começo ao fim na versão Steam: 4.539 modelos e todas as suas texturas, sem falhas. Os modelos dos estacionamentos foram convertidos depois, também sem falhas.
- 18 imagens do mapa remontado foram desenhadas com os modelos extraídos, [`placements.csv`](../map/data/placements.csv) e [`lights.csv`](../map/data/lights.csv). Pistas, placas, prédios e árvores ficaram no lugar, e as placas ficaram legíveis, sem espelhar.
- [`extract_map_data.py`](../map/scripts/extract_map_data.py) rodou do começo ao fim na versão da Steam e deu as mesmas tabelas que estão na pasta `data`.

Falta ou não foi testado:

- **O [`rebuild_in_blender.py`](../map/scripts/rebuild_in_blender.py) não foi rodado dentro do Blender.** As etapas dele foram testadas com um substituto do Blender, e as posições, com um visualizador nosso. Comece por uma área pequena.

Os dados vieram da versão do jogo de dezembro de 2026. Uma atualização pode mudar o mapa. Material de consulta feito por fã; o jogo e seus modelos pertencem aos seus donos.
