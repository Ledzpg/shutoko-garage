# Como extrair as texturas dos carros dos oponentes do Tokyo Xtreme Racer (2025)

[English version](extracting-car-textures.md)

Como tirar as pinturas e as outras texturas dos carros dos oponentes da versão de PC do jogo, em arquivos PNG, e como colocar uma editada de volta como mod.

Os passos foram feitos na versão da Steam em dezembro de 2026, no Windows 10, com o retoc 0.1.5, Python 3 e Pillow. Eles extraíram 669 arquivos de 81 carros sem nenhum erro. Uma atualização do jogo pode mudar os caminhos ou a chave de criptografia.

Os arquivos do jogo são apenas lidos, nunca alterados. As texturas pertencem à produtora do jogo: use-as para fins pessoais e mods, e não as publique como se fossem suas.

## Resumo

1. Consiga o `retoc.exe` e a chave AES do jogo.
2. Extraia as pastas de texturas dos carros que você quer com `retoc to-legacy`.
3. Converta o resultado para PNG com o script deste guia.
4. Procure `*_CusVinyl.png`: essa é a pintura.
5. Para colocar uma imagem editada de volta no jogo, veja a seção 7.

## 1. Do que você precisa

| Item | Observações |
|---|---|
| O jogo instalado | São lidos cerca de 10 GB de arquivos do jogo. Feche o jogo antes. |
| [retoc](https://github.com/trumank/retoc/releases) | Ferramenta de linha de comando que lê os arquivos da Unreal Engine 5 (`.utoc` / `.ucas`). Este guia usou a versão 0.1.5. |
| `oo2core_9_win64.dll` | A biblioteca de descompressão Oodle. O retoc 0.1.5 já traz um endereço para baixá-la. Se ele avisar que falta a Oodle, coloque uma cópia do arquivo ao lado do `retoc.exe`. |
| A chave AES do jogo | Os arquivos são criptografados. A chave **não está incluída aqui**: você precisa encontrá-la na sua própria cópia do jogo. É uma chave de 256 bits, escrita como `0x` seguido de 64 dígitos hexadecimais. |
| [Python 3](https://www.python.org/downloads/) e Pillow | Só para converter as imagens. Instale o Pillow com `pip install pillow`. |
| Espaço em disco | Cerca de 2,4 GB para os arquivos extraídos dos 81 carros, mais os arquivos PNG. |

Crie uma pasta de trabalho, por exemplo `C:\txr`, e coloque o `retoc.exe` nela. Salve a chave em um arquivo de texto chamado `aes.txt` na mesma pasta, sem mais nada dentro. Não publique esse arquivo nem capturas de tela que mostrem a chave.

## 2. Onde ficam as texturas

Os arquivos ficam na pasta `Paks` do jogo:

```
<biblioteca da Steam>\steamapps\common\TokyoXtremeRacer\TokyoXtremeRacer\Content\Paks
```

Dentro deles, cada carro tem a sua pasta. A maioria dos carros de oponentes fica em `Body/Custom`; alguns ficam em `Body/Demo`, `Body/OtherCar` ou na pasta de uma montadora:

```
TokyoXtremeRacer/Content/ITSB/ArtAssets/Models/Car/Body/Custom/<CAR>/Textures/
TokyoXtremeRacer/Content/ITSB/ArtAssets/Models/Car/Wheel/Custom/<CAR>/Textures/
```

`<CAR>` (o carro) é o código interno da tabela da seção 6. Por exemplo, `VMGCuKH` é o carro do GOLDEN HANNYA.

Para listar todos os arquivos que existem, sem extrair nada (PowerShell):

```powershell
cd C:\txr
$paks = "C:\Program Files (x86)\Steam\steamapps\common\TokyoXtremeRacer\TokyoXtremeRacer\Content\Paks"
$key = (Get-Content aes.txt -Raw).Trim()
.\retoc.exe -a $key list "$paks\pakchunk0-Windows.utoc" | Select-String "Car/Body/Custom" | Out-File list.txt
```

Mude `$paks` se a sua biblioteca da Steam estiver em outro lugar.

## 3. Extrair

### Um ou alguns carros

Abra o PowerShell e rode, trocando os códigos em `$cars`:

```powershell
cd C:\txr
$paks = "C:\Program Files (x86)\Steam\steamapps\common\TokyoXtremeRacer\TokyoXtremeRacer\Content\Paks"
$key = (Get-Content aes.txt -Raw).Trim()
$cars = "BCNR33CuSI2", "VMGCuKH"
$filter = $cars | ForEach-Object { "-f"; "/$_/Textures/" }
.\retoc.exe -a $key to-legacy --version UE5_6 --no-shaders --no-script-objects @filter $paks extracted
```

### Todos os carros dos oponentes

Use os mesmos comandos com esta lista:

```powershell
$cars = @(
  "AE86LCuGA", "AE86LCuRM", "AE86TCuRG", "AP1CuRW", "BCNR33CuSI", "BCNR33CuSI2",
  "BK3PCuPG", "BNR32CuCM", "BNR34CuEM", "BNR34CuKO", "BNR34CuMINIGT", "BNR34CuZE",
  "BPFJ3RCuGS", "CZ4ACuCM", "CZ4ACuSB", "CZ4ACuSE", "CZ4ACuXN", "DB06CuIN",
  "DB06CuTS", "DK4ACuWF", "EA21RCuDR", "FD3SCuDF", "FD3SCuSN", "FD3SCuTG",
  "FD3SCuWC", "FL5CuMINIGT", "GB121", "GB121CuMINIGT", "GCZ32CuKH", "GCZ32CuSA",
  "GDBFCuLC", "GRS184CuSR", "GXPA16CuSA", "JZA70CuFM", "JZA70CuTU", "JZA80CuDeFT",
  "JZA80CuMINIGT", "JZA80CuNA", "JZA80CuSH", "JZA80CuSN", "JZA80CuST", "JZA80DeBO",
  "JZX100CuIT", "LA400KCuGL", "LA400KCuTD", "LFA10CuCD", "NA2CuDeLB", "NA2CuLD",
  "NA2DeRK", "NC1CuRE", "NC1MCuFM", "NC1MCuFW", "OtTAXI", "R35MCuEX",
  "R35MCuSI", "RZ34CuMD", "S30CuUN", "SE3PCuMA", "SE3PCuMC", "VABCuCD",
  "VABCuDeCD", "VABCuYT", "VABDeDA", "VBHCuPL", "VBHCuTL", "VMGCuKD",
  "VMGCuKH", "VMGCuKO", "Z16ACuDS", "Z16ACuON", "Z16ACuSK", "Z33CuKD",
  "Z34CuMR", "ZC6CuJA", "ZD8CuDW", "ZD8CuTR", "ZN6CuBH", "ZN6CuRG",
  "ZN6CuRG2", "ZN8CuRS", "ZN8CuRZ"
)
```

O que as opções fazem:

| Opção | Significado |
|---|---|
| `-a $key` | A chave AES |
| `to-legacy` | Converte os arquivos empacotados para os clássicos `.uasset` / `.uexp` / `.ubulk` |
| `--version UE5_6` | A versão da engine usada com este jogo |
| `--no-shaders --no-script-objects` | Pula partes que não são necessárias para as texturas |
| `-f <texto>` | Só os arquivos cujo caminho contém esse texto. Pode ser repetida. As barras em volta do código são importantes: sem elas, `BCNR33CuSI` também encontraria `BCNR33CuSI2`. |
| `$paks` | Informe a pasta `Paks` inteira, e não um arquivo só, porque os itens fazem referência uns aos outros entre os arquivos |
| `extracted` | Pasta de saída |

Cada textura vira até três arquivos, que precisam ficar juntos:

- `.uasset`: nomes e referências
- `.uexp`: tamanho, formato dos pixels e, nas texturas pequenas, os pixels
- `.ubulk`: os pixels dos tamanhos grandes, do maior para o menor (as texturas menores não têm esse arquivo)

## 4. Converter para PNG

Salve isto como `tex2png.py` na pasta de trabalho (os comentários e as mensagens do script estão em inglês):

```python
"""Convert Unreal textures (.uasset + .uexp + .ubulk, as written by "retoc to-legacy") to PNG.
Usage:  python tex2png.py <folder with extracted files> <output folder>
Needs:  pip install pillow
"""
import io, os, re, struct, sys
from PIL import Image

# Unreal pixel format -> (DXGI format, bytes per pixel)
FORMATS = {b"PF_DXT1": (71, .5), b"PF_DXT3": (74, 1), b"PF_DXT5": (77, 1), b"PF_BC4": (80, .5),
           b"PF_BC5": (83, 1), b"PF_BC7": (98, 1), b"PF_B8G8R8A8": (87, 4)}


def decode(uexp):
    data = open(uexp, "rb").read()
    found = re.search(rb"PF_\w+", data)
    if not found:
        return None                                   # not a texture
    name, at = found.group(), found.start()
    width, height = struct.unpack_from("<ii", data, at - 16)
    if name not in FORMATS:
        raise ValueError("pixel format " + name.decode())
    dxgi, size = FORMATS[name]
    need = int(((width + 3) // 4 * 4) * ((height + 3) // 4 * 4) * size) if size != 4 else width * height * 4
    bulk = uexp[:-5] + ".ubulk"
    if os.path.exists(bulk):                          # the largest mip comes first
        pixels = open(bulk, "rb").read(need)
    else:                                             # small textures live inside the .uexp
        start = found.end() + 13
        pixels = data[start:start + need]
    if len(pixels) < need:
        raise ValueError(f"only {len(pixels)} of {need} bytes")
    if name == b"PF_B8G8R8A8":
        return Image.frombytes("RGBA", (width, height), pixels, "raw", "BGRA")
    dds = (b"DDS " + struct.pack("<7I", 124, 0x81007, height, width, need, 0, 0) + b"\0" * 44
           + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0)
           + struct.pack("<5I", dxgi, 3, 0, 1, 0))
    image = Image.open(io.BytesIO(dds + pixels))
    image.load()
    return image


source, target = sys.argv[1:3]
done = failed = 0
for folder, _, files in os.walk(source):
    for file in sorted(files):
        if not file.lower().endswith(".uexp"):
            continue
        path = os.path.join(folder, file)
        car = os.path.basename(os.path.dirname(folder))     # .../<car>/Textures/<file>
        try:
            image = decode(path)
            if image is None:
                continue
            os.makedirs(os.path.join(target, car), exist_ok=True)
            image.save(os.path.join(target, car, file[:-5] + ".png"))
            done += 1
        except Exception as error:
            failed += 1
            print("FAILED", car, file, error)
print(done, "textures converted,", failed, "failed")
```

Depois rode:

```powershell
pip install pillow
python tex2png.py extracted png
```

Você terá uma pasta por carro dentro de `png`. Converter todos os carros leva alguns minutos. O script lê só a maior versão de cada textura (mip 0).

**Alternativa com janela:** o [FModel](https://fmodel.app/) consegue navegar pelos arquivos e salvar texturas em PNG. Ele precisa da mesma chave AES e da engine definida como UE 5.6, e pode pedir um arquivo de mapeamento (`.usmap`) deste jogo. Esse caminho não foi testado para este guia.

## 5. O que é cada textura

| Final do nome | Conteúdo |
|---|---|
| `_CusVinyl` | **A pintura.** Cor em RGB; o alfa diz onde o desenho cobre a cor de base. |
| `_CusVinyl_MRS`, `_Metal` | Propriedades da superfície da pintura (metálico e rugosidade, a julgar pelo nome; os canais exatos não foram conferidos) |
| `_Pearl`, `_Glitter`, `_GlitterMask`, `_BodyEF`, `_effect` | Efeitos especiais de pintura em alguns carros |
| `_BodyParts_Base` | Cor das grades, luzes, acabamentos e outras peças |
| `_BodyParts_Nomal` / `_Normal` | Mapa de normais, que dá o relevo (os próprios arquivos do jogo muitas vezes escrevem o nome errado) |
| `_BodyParts_MRS`, `_Mask`, `_EmiMask` | Propriedades da superfície e máscaras, como as partes que acendem |
| `_BrakeParts_Base` | Freios |
| `_UnderShadow_Base` | Sombra embaixo do carro |
| `_Wheel_00_Base`, `_Wheel_00_Metal` | Rodas |

### As partes transparentes de uma pintura

Onde o alfa de `_CusVinyl` é 0, o carro mostra a cor de base, então um visualizador de imagens pode mostrar cores estranhas ou nada ali. A cor de base não está na textura. Ela é o parâmetro `BaseColor` do material de pintura do carro, e a seção 6 traz essa cor já convertida para hexadecimal comum. Para ver a pintura como ela fica no carro:

```
resultado = cor de base x (1 - alfa) + pintura x alfa
```

No Photoshop, GIMP ou similar, é a pintura por cima de uma camada preenchida com a cor de base. O jogo ainda soma metálico, perolado e reflexos, então a cor na tela será um pouco diferente.

### Aplicar em um modelo 3D

A pintura usa o primeiro canal UV (canal 0) da malha da carroceria e vale só para as partes pintadas. As malhas ficam na mesma pasta do carro, fora de `Textures`.

### Nomes de arquivo que fogem do padrão

- Alguns terminam em `_CusViny`, sem o "l" final.
- `BPFJ3RCuGS` usa `T_BRFJ3RCuGS_CusVinyl`; `ZD8CuDW` usa `T_ND8CuDW_CusViny`; `FD3SCuDF` usa `FD3S_CusVinyl`.
- `GRS184CuSR` e `OtTAXI` terminam em `_Vinyl`.

Siga a tabela abaixo, que vem da textura para a qual o material de pintura de cada carro aponta, e não dos nomes dos arquivos.

## 6. Carros, pinturas e cores de base

"Oponente" é o nome na versão em inglês do jogo. Um traço quer dizer que nenhum oponente da nossa tabela dirige exatamente aquele carro: muitos são carros especiais ou outras versões do mesmo carro. "Nenhuma" quer dizer que o material de pintura não tem textura de pintura. "Não definida" quer dizer que o material não define uma cor de base própria.

| Código | Nome do carro | Oponente | Textura da pintura | Texturas extras da pintura | Cor de base |
|---|---|---|---|---|---|
| `AE86LCuGA` | ROLLING GAL NO. 1 | ROLLING GAL NO. 1 | `T_AE86LCuGA_CusVinyl` | - | `#000000` |
| `AE86LCuRM` | ROLLING MASTER | ROLLING MASTER | `T_AE86LCuRM_CusVinyl` | - | `#ff4639` |
| `AE86TCuRG` | ROLLING GUY NO. 1 | ROLLING GUY NO. 1 | `T_AE86TCuRG_CusViny` | - | `#3f3f3f` |
| `AP1CuRW` | RUMORED WRITER | RUMORED WRITER | `T_AP1CuRW_CusVinyl` | `T_AP1CuRW_CusVinyl_MRS` | `#f7e6f3` |
| `BCNR33CuSI` | POLARIS | - | `T_BCNR33CuSI_CusVinyl` | - | `#4b5865` |
| `BCNR33CuSI2` | POLARIS | ETERNAL POLARIS | `T_BCNR33CuSI2_CusVinyl` | - | `#4b5865` |
| `BK3PCuPG` | PLAYFUL GENTLEMAN | PLAYFUL GENTLEMAN | `T_BK3PCuPG_CusVinyl` | - | `#000000` |
| `BNR32CuCM` | HASEGAWA GAL MAI | CHARACTER MODEL MAI | `BNR32CuCM_CusVinyl` | - | `#4b5865` |
| `BNR34CuEM` | UNRIVALED EMPEROR | UNRIVALED EMPEROR | `T_BNR34CuEM_CusVinyl` | `T_BNR34CuEM_CusVinyl_MRS` | `#0d00ff` |
| `BNR34CuKO` | IRON R | - | `T_BNR34CuKO_CusVinyl` | - | `#31312f` |
| `BNR34CuMINIGT` | GT-R MINI GT CUSTOM | - | `T_BNR34CuMINIGT_CusVinyl` | - | `#000000` |
| `BNR34CuZE` | RECORD:0 | RECORD:0 | `T_BNR34CuZE_CusVinyl` | `T_BNR34CuZE_CusVinyl_MRS` | `#2348de` |
| `BPFJ3RCuGS` | SHUWA SHUWA | SHUWA SHUWA STRONG | `T_BRFJ3RCuGS_CusVinyl` | `T_BRFJ3RCuGS_CusVinyl_Metal` | não definida |
| `CZ4ACuCM` | CRAZY MONKEY | CRAZY MONKEY | `T_CZ4ACuCM_CusVinyl` | - | `#deff00` |
| `CZ4ACuSB` | SKULL BULLET | SKULL BULLET | `T_CZ4ACuSB_CusVinyl` | - | não definida |
| `CZ4ACuSE` | SANDSTORM EMPEROR | SANDSTORM EMPEROR | `T_CZ4ACuSE_CusVinyl` | `T_CZ4ACuSE_CusVinyl_MRS` | `#ffff00` |
| `CZ4ACuXN` | RECORD:X | RECORD:X | `T_CZ4ACuXN_CusVinyl` | `T_CZ4ACuXN_CusVinyl_MRS` | `#e30000` |
| `DB06CuIN` | THE BASTARD | SNAKE EYES | `T_DB06CuIN_Cusvinyl` | `T_DB06CuIN_Cusvinyl_MRS` | `#ff0000` |
| `DB06CuTS` | MR.KAWAGOE | KAWAGOE HANDSOME | `T_DB06CuTS_CusVinyl` | - | `#fffcf2` |
| `DK4ACuWF` | WHITE FAIRY | THE ENCHANTING WHITE FAIRY | `T_DK4ACuWF_CusVinyl` | - | `#ffe9f6` |
| `EA21RCuDR` | DEVIL ROAD RUN! | DEVIL ROAD RUN | `T_EA21RCuDR_CusVinyl` | - | `#6520e3` |
| `FD3SCuDF` | DIRTY FOX | DIRTY FOX | `FD3S_CusVinyl` | - | `#05c6e5` |
| `FD3SCuSN` | SILVER NOBLEMAN | SILVER NOBLEMAN | `T_FD3SCuSN_CusViny` | `T_FD3SCuSN_CusViny_MRS` | `#f3f3f3` |
| `FD3SCuTG` | TAILGUNNER | PURSUING TAILGUNNER | nenhuma | - | `#c20000` |
| `FD3SCuWC` | WHITE CHARISMA | WHITE CHARISMA | `T_FD3SCuWC_CusViny` | - | `#d5d6da` |
| `FL5CuMINIGT` | CIVIC MINI GT CUSTOM | - | `T_FL5CuMINIGT_CusVinyl` | - | `#000000` |
| `GB121` | Datsun Sunny Truck 1200 Long Body Deluxe (GB121) '79 | - | nenhuma | - | não definida |
| `GB121CuMINIGT` | Sunny Truck MINI GT CUSTOM | - | `T_GB121CuMINIGT_CusVinyl` | `T_GB121CuMINIGT_CusVinyl_MRS` | `#f25200` |
| `GCZ32CuKH` | GOLDEN Z | - | `T_GCZ32CuKH_CusVinyl` | - | `#cdb600` |
| `GCZ32CuSA` | HASEGAWA GAL AI | SCALE MODEL AI | `T_GCZ32CuSA_CusVinyl` | `T_GCZ32CuSA_CusVinyl_MRS` | `#c4a7ff` |
| `GDBFCuLC` | LIGHTSPEED COURIER | LIGHTSPEED COURIER | `T_GDBFCuLC_CusVinyl` | - | não definida |
| `GRS184CuSR` | SPORTS SLAYER | SPORTS SLAYER | `T_GRS184CuSR_Vinyl` | - | `#efc000` |
| `GXPA16CuSA` | MS.YOKOHAMA | YOKOHAMA CUTIE | `T_GXPA16CuSA_CusVinyl` | `T_GXPA16CuSA_CusVinyl_MRS` | não definida |
| `JZA70CuFM` | HASEGAWA GAL MII | FIGURE MII | `T_JZA70CuFM_CusVinyl` | - | `#312926` |
| `JZA70CuTU` | WEEKLY TUESDAY | TUESDAY'S BIG TEACHER | `T_JZA70CuTU_CusVinyl` | - | não definida |
| `JZA80CuDeFT` | FLOWER TARO | FLOWER SELLER TARO | `T_JZA80CuDeFT_CusVinyl` | - | `#f9f9f9` |
| `JZA80CuMINIGT` | SUPRA MINI GT CUSTOM | - | `T_JZA80CuMINIGT_CusVinyl` | - | `#000000` |
| `JZA80CuNA` | NAMAHAGE | NAMAHAGE | `T_JZA80CuNA_CusVinyl` | `T_JZA80CuNA_CusVinyl_MRS` | não definida |
| `JZA80CuSH` | SHADOW EYES | SHADOW EYES | `T_JZA80CuSH_CusVinyl` | `T_JZA80CuSH_CusVinyl_MRS` | não definida |
| `JZA80CuSN` | REVENGE EYES | REVENGE EYES | `T_JZA80CuSN_CusVinyl` | `T_JZA80CuSN_CusVinyl_MRS` | não definida |
| `JZA80CuST` | STEEL HEART | STEEL HEART | `T_JZA80CuST_CusVinyl` | `T_JZA80CuST_CusVinyl_MRS` | `#ff99ff` |
| `JZA80DeBO` | BOMEX Racing GT CONCEPT V001 | - | `T_JZA80DeBO_CusVinyl` | - | `#f9f9f9` |
| `JZX100CuIT` | ITTETSU | STUBBORN STRAIGHT | `T_JZX100CuIT_CusVinyl_1`, `T_JZX100CuIT_CusVinyl_2` | `T_JZX100CuIT_CusVinyl_MRS1`, `T_JZX100CuIT_CusVinyl_MRS2` | `#ededed` |
| `LA400KCuGL` | GOLD LICENSE | GOLD LICENSE | `T_LA400KCuGL_CusVinyl` | `T_LA400KCuGL_CusVinyl_Metal` | `#86711b` |
| `LA400KCuTD` | TRANCE DRIVE | TRANCE DRIVE | `T_LA400KCuTD_CusVinyl` | - | `#457cff` |
| `LFA10CuCD` | CYBER LFA | CYBER DAME | nenhuma | - | não definida |
| `NA2CuDeLB` | LOYAL BUTLER | LOYAL BUTLER | `T_NA2CuDeLB_CusVinyl` | `T_NA2CuDeLB_CusVinyl_MRS` | não definida |
| `NA2CuLD` | NIGHTMARE | DREAMING SPIRIT | `T_NA2CuLD_CusVinyl` | - | `#c8b27a` |
| `NA2DeRK` | RouteKS BODY KIT NA2 | - | `T_NA2DeRK_CusVinyl` | `T_NA2DeRK_CusVinyl_MRS` | não definida |
| `NC1CuRE` | THE LEGEND | SWIFT EMPEROR | `T_NC1CuRE_CusVinyl` | `T_NC1CuRE_CusVinyl_MRS` | não definida |
| `NC1MCuFM` | PRINCE | FOREIGN PRINCE | `T_NC1MCuFM_CusViny` | - | `#fdfdff` |
| `NC1MCuFW` | PRINCESS | FOREIGN PRINCESS | `T_NC1MCuFW_CusViny` | - | `#eeeef0` |
| `OtTAXI` | CROWN ATHLETE G Package (GRS184) '05 | - | `T_OtTAXI_Vinyl` | - | `#dfdbd3` |
| `R35MCuEX` | REX EX MACHINA | MACHINE LIGHT KING | `T_R35MCuEX_CusVinyl` | `T_R35MCuEX_CusVinyl_MRS` | `#bcbcbc` |
| `R35MCuSI` | ETERNAL POLARIS | - | `T_R35MCuSI_CusVinyl` | `T_R35MCuSI_CusVinyl_MRS`, `T_R35MCuSI_CusVinyl_Glitter`, `T_R35MCuSI_CusVinyl_Pearl` | `#303c4a` |
| `RZ34CuMD` | MONEY DREAM | MONEY DREAM | `T_RZ34CuMD_CusVinyl` | `T_RZ34CuMD_CusVinyl_MRS` | `#ff6400` |
| `S30CuUN` | UNKNOWN | ??? | nenhuma | - | `#005995` |
| `SE3PCuMA` | GLOOMY ANGEL | MELANCHOLIC ANGEL | `T_SE3PCuMA_CusViny` | - | `#ffffff` |
| `SE3PCuMC` | MIDNIGHT CINDERELLA | CINDERELLA PAST MIDNIGHT | `T_SE3PCuMC_CusViny` | - | não definida |
| `VABCuCD` | CRIMSON DEVIL | CRIMSON DEVIL | `T_VABCuCD_CusVinyl` | `T_VABCuCD_CusVinyl_MRS` | `#ffe189` |
| `VABCuDeCD` | CHIC DASH | CHIC SPRINT | `T_VABCuDeCD_CusVinyl` | - | `#4f4e4c` |
| `VABCuYT` | YAMI TENGU | DARK TENGU | `T_VABCuYT_CusVinyl` | - | `#000000` |
| `VABDeDA` | WRX STI ELECTRICO | - | nenhuma | - | `#9d9c99` |
| `VBHCuPL` | WAILING PLUTO | WAILING PLUTO | `T_VBHCuPL_CusVinyl` | - | `#00ffc0` |
| `VBHCuTL` | TORNADO OF LOVE | TORNADO OF LOVE | `T_VBHCuTL_CusVinyl` | - | `#ffd1d3` |
| `VMGCuKD` | KURENAI DOZ | CRIMSON BOY | `T_VMGCuKD_CusVinyl` | `T_VMGCuKD_CusVinyl_Metal` | `#e90000` |
| `VMGCuKH` | KONJIKI HANNYA | GOLDEN HANNYA | `T_VMGCuKH_CusVinyl` | - | `#cdb600` |
| `VMGCuKO` | KUROGANE OKINA | IRON OLD MAN | `T_VMGCuKO_CusVinyl` | - | `#31312f` |
| `Z16ACuDS` | DYING STAR | DYING STAR | `T_Z16ACuDS_CusVinyl` | `T_Z16ACuDS_CusVinyl_MRS` | `#264cb0` |
| `Z16ACuON` | RECORD:01 | RECORD:01 | `T_Z16ACuON_CusVinyl` | - | `#504e4d` |
| `Z16ACuSK` | SPIRIT KIRIKO | SPIRIT KIRIKO | `T_Z16ACuSK_CusVinyl` | `T_Z16ACuSK_CusVinyl_MRS`, `T_Z16ACuSK_CusVinyl_GlitterMask` | não definida |
| `Z33CuKD` | CRIMSON Z | - | `T_Z33CuKD_CusVinyl` | `T_Z33CuKD_CusVinyl_Metal` | `#ff0000` |
| `Z34CuMR` | MIDNIGHT ROSE | MIDNIGHT ROSE | `T_Z34CuMR_CusVinyl` | `T_Z34CuMR_CusViny_MRS` | `#c4a7ff` |
| `ZC6CuJA` | JACKKNIFE | TREACHEROUS JACKKNIFE | `T_ZC6CuJA_CusVinyl` | - | `#deaa5c` |
| `ZD8CuDW` | CHIRITSUMO | EVERY-LITTLE-BIT WARRIOR | `T_ND8CuDW_CusViny` | - | `#000000` |
| `ZD8CuTR` | THUNDER ROAD | THUNDER ROAD | `T_ZD8CuTR_CusViny` | `T_ZD8CuTR_CusViny_MRS` | `#e4e6f3` |
| `ZN6CuBH` | BLOODHOUND | BLOODHOUND | `T_ZN6CuBH_CusViny` | - | `#5f3d79` |
| `ZN6CuRG` | ROULETTE GUY NO. 1 | ROULETTE GUY NO. 1 | `T_ZN6CuRG_CusVinyl` | - | `#007332` |
| `ZN6CuRG2` | ROULETTE GUY NO. 2 | ROULETTE GUY NO. 2 | `T_ZN6CuRG2_CusVinyl` | - | `#007332` |
| `ZN8CuRS` | RISING SEAMAN | RISING SEAMAN | `T_ZN8CuRS_CusViny` | - | `#acb5bc` |
| `ZN8CuRZ` | RETURN OF ZORO | RETURN OF ZORRO | `T_ZN8CuRZ_CusViny` | - | `#ffd300` |

## 7. Colocar texturas editadas de volta (mods)

O jogo não lê arquivos PNG. Um PNG editado precisa voltar para os arquivos originais da textura, e eles são empacotados em um pequeno arquivo extra. Os arquivos do próprio jogo não são alterados.

O que foi conferido, com o carro `VMGCuKH` (GOLDEN HANNYA):

- As 669 texturas voltaram de PNG para arquivos de textura, sem edição, idênticas byte a byte.
- Um pacote feito com a pintura original, sem edição, contém exatamente os mesmos dados e identificadores do arquivo do jogo.
- Uma pintura editada foi empacotada, extraída de novo e ficou igual aos arquivos editados.
- **A pintura editada foi carregada no jogo aberto** (versão da Steam, dezembro de 2026) a partir da pasta `Paks\~mods`. Ela apareceu no carro na garagem, com o resto da pintura sem mudança.

Só essa pintura foi testada no jogo. Usar a pintura de um carro em outro e editar outros tipos de textura não foram testados lá.

### Passo 1: editar o PNG

Use o PNG da seção 4 deste guia. Mantenha o tamanho e o canal alfa: em uma pintura, alfa 255 mostra o seu desenho e alfa 0 mostra a cor de base. No GIMP e no Photoshop, confira se a exportação mantém a transparência.

### Passo 2: voltar para textura

Você precisa dos arquivos `.uasset`, `.uexp` e `.ubulk` originais da seção 3, ainda dentro das pastas `TokyoXtremeRacer/...`. Salve isto como `png2tex.py` na pasta de trabalho:

```python
"""Put an edited PNG back into an Unreal texture (.uasset + .uexp + .ubulk, as written by "retoc to-legacy").
Usage:  python png2tex.py <original .uexp> <edited .png> <mod folder>
        python png2tex.py <original .uexp> <edited .png> <mod folder> --as <other car's original .uexp>
The mod folder gets the same "TokyoXtremeRacer/..." path as the original file. The original files are not changed.
With --as, the picture replaces the texture of the other car (the PNG is resized if needed).
Needs:  pip install "pillow>=11.2"
"""
import io, os, re, shutil, struct, sys
from PIL import Image, ImageChops

# Unreal pixel format -> (DXGI format, bytes per 4x4 block, name Pillow writes)
FORMATS = {"PF_DXT1": (71, 8, "DXT1"), "PF_DXT5": (77, 16, "DXT5"), "PF_BC5": (83, 16, "BC5"),
           "PF_BC7": (98, 16, None), "PF_B8G8R8A8": (87, 64, None)}


def read(uexp):
    """Format, size and the place of every mip: (file, offset, length, width, height)."""
    data = open(uexp, "rb").read()
    found = re.search(rb"PF_\w+", data)
    if not found:
        sys.exit("not a texture: " + uexp)
    name = found.group().decode()
    if name not in FORMATS:
        sys.exit("pixel format not supported: " + name)
    width, height = struct.unpack_from("<ii", data, found.start() - 16)
    bulk = uexp[:-5] + ".ubulk"
    bulk = open(bulk, "rb").read() if os.path.exists(bulk) else b""
    at, count = found.end() + 9, struct.unpack_from("<i", data, found.end() + 5)[0]
    mips, used = [], 0
    for i in range(count):
        w, h = max(1, width >> i), max(1, height >> i)
        size = w * h * 4 if name == "PF_B8G8R8A8" else ((w + 3) // 4) * ((h + 3) // 4) * FORMATS[name][1]
        at += 4                                       # index of the data
        if used + size <= len(bulk):
            mips.append(("bulk", used, size, w, h))
            used += size
        else:
            mips.append(("uexp", at, size, w, h))
            at += size
        if struct.unpack_from("<ii", data, at) != (w, h):
            sys.exit(f"unexpected layout at mip {i}")
        at += 12
    if used != len(bulk):
        sys.exit("the .ubulk file does not match the .uexp file")
    return name, width, height, mips, data, bulk


def decode(name, w, h, raw):
    if name == "PF_B8G8R8A8":
        return Image.frombytes("RGBA", (w, h), raw, "raw", "BGRA")
    head = (b"DDS " + struct.pack("<7I", 124, 0x81007, h, w, len(raw), 0, 0) + b"\0" * 44
            + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0)
            + struct.pack("<5I", FORMATS[name][0], 3, 0, 1, 0))
    image = Image.open(io.BytesIO(head + raw))
    image.load()
    return image


def encode(name, image):
    if name == "PF_B8G8R8A8":
        return image.convert("RGBA").tobytes("raw", "BGRA")
    if not FORMATS[name][2]:
        sys.exit(name + " cannot be written by this script: use the Unreal Editor for this texture")
    w, h = image.size
    if w % 4 or h % 4:                                # the smallest mips still use whole 4x4 blocks
        full = Image.new(image.mode, ((w + 3) // 4 * 4, (h + 3) // 4 * 4))
        for x in range(0, full.width, w):
            for y in range(0, full.height, h):
                full.paste(image, (x, y))
        image = full
    out = io.BytesIO()
    image.save(out, "DDS", pixel_format=FORMATS[name][2])
    size = ((image.width + 3) // 4) * ((image.height + 3) // 4) * FORMATS[name][1]
    return out.getvalue()[-size:]


def shrink(image, size):
    return image if image.size == size else image.resize(size, Image.Resampling.BOX)


def merge(name, new, old, before, after):
    """Blocks that were not edited keep the original bytes, so they lose no quality."""
    if name == "PF_B8G8R8A8" or before.size != after.size or min(after.size) < 4:
        return new if before.tobytes() != after.tobytes() else old
    parts = ImageChops.difference(before, after).split()
    diff = parts[0]
    for part in parts[1:]:
        diff = ImageChops.lighter(diff, part)
    changed = diff.point([0] + [255] * 255).reduce(4).tobytes()
    step, out = FORMATS[name][1], bytearray(old)
    for i, edited in enumerate(changed):
        if edited:
            out[i * step:(i + 1) * step] = new[i * step:(i + 1) * step]
    return bytes(out)


args = sys.argv[1:]
target = None
if "--as" in args:
    i = args.index("--as")
    target = args[i + 1]
    del args[i:i + 2]
if len(args) != 3:
    sys.exit(__doc__)
source, png, folder = args
target = target or source
name, width, height, mips, uexp, bulk = read(target)
files = {"uexp": bytearray(uexp), "bulk": bytearray(bulk)}
first = mips[0]
before = decode(name, width, height, bytes(files[first[0]][first[1]:first[1] + first[2]]))
after = Image.open(png).convert(before.mode)
if after.size != (width, height):
    print(f"resizing {after.size} to {(width, height)}")
    after = after.resize((width, height), Image.Resampling.LANCZOS)
for where, at, size, w, h in mips:
    a, b = shrink(before, (w, h)), shrink(after, (w, h))
    if a.tobytes() == b.tobytes():
        continue
    old = bytes(files[where][at:at + size])
    new = merge(name, encode(name, b), old, a, b)
    if len(new) != size:
        sys.exit("wrong size after compressing")
    files[where][at:at + size] = new
path = os.path.abspath(target).replace("\\", "/")
inside = re.search("/(TokyoXtremeRacer/(Content|Plugins)/.*)", path)
if not inside:
    sys.exit("keep the original file inside its TokyoXtremeRacer/... folders")
out = os.path.join(folder, inside.group(1)).replace("\\", "/")
os.makedirs(os.path.dirname(out), exist_ok=True)
shutil.copyfile(target[:-5] + ".uasset", out[:-5] + ".uasset")
open(out, "wb").write(files["uexp"])
if bulk:
    open(out[:-5] + ".ubulk", "wb").write(files["bulk"])
print("written:", out, name, f"{width}x{height}", len(mips), "mips")
```

Depois, por exemplo:

```powershell
pip install "pillow>=11.2"
$tex = "TokyoXtremeRacer/Content/ITSB/ArtAssets/Models/Car/Body/Custom/VMGCuKH/Textures/T_VMGCuKH_CusVinyl"
python png2tex.py "extracted/$tex.uexp" "editada.png" mod
```

Rode uma vez para cada textura que você mudou, sempre com a mesma pasta `mod`. O script também refaz todos os tamanhos menores. As partes da imagem em que você não mexeu mantêm os dados originais; as editadas são comprimidas de novo, com uma pequena perda.

Ele grava texturas DXT1, DXT5, BC5 e sem compressão. Ele não grava texturas **BC7** editadas (25 das 669): para essas, use o Unreal Editor.

### Passo 3: empacotar

```powershell
mkdir pak
.\retoc.exe to-zen --version UE5_6 mod "pak\zz_MinhaPintura_P.utoc"
```

Isso cria três arquivos que precisam ficar juntos: `.utoc`, `.ucas` e `.pak`. Mantenha o `_P` no final do nome: a Unreal dá prioridade a esses arquivos sobre os normais. A chave AES não é necessária neste passo.

### Passo 4: instalar e remover

1. Feche o jogo.
2. Crie uma pasta chamada `~mods` dentro da pasta `Paks` do jogo e copie os três arquivos para lá.
3. Abra o jogo e veja o carro.

Para remover o mod, feche o jogo e apague os três arquivos. Faça o mesmo se o jogo não abrir ou se o carro ficar errado. Depois de uma atualização do jogo, extraia o original de novo e refaça o mod.

O mod muda a textura em todos os carros que a usam, inclusive no do oponente.

### Usar uma pintura em outro carro

```powershell
python png2tex.py "<carro da pintura>.uexp" "pintura.png" mod --as "<carro de destino>.uexp"
```

Isso grava a imagem na textura de pintura do carro de destino. O que esperar:

- Cada pintura é desenhada para o mapa UV de uma carroceria. No mesmo modelo, com a mesma carroceria, há boa chance de encaixar. Em um modelo diferente, o desenho vai cair nos lugares errados, e você terá que mover as partes à mão.
- Um jeito prático é abrir a pintura do próprio carro de destino como camada de guia e colocar sobre ela os logos e as formas recortados do outro PNG.
- O carro de destino precisa ter uma textura de pintura própria. Os carros marcados com "nenhuma" na seção 6 e a maioria dos carros normais não têm uma no material de pintura, então trocar uma textura não basta para eles.
- A cor de base não vai junto: ela é um parâmetro do material (seção 6).
- `_MRS`, `_Metal` e outras texturas que acompanham a pintura do carro de destino continuam seguindo o desenho antigo. Edite ou troque essas também, senão o brilho vai mostrar as formas antigas.
- Não converta um mapa de normais ou uma máscara como se fosse uma pintura. Troque cada tipo de textura pelo mesmo tipo.

## 8. Problemas

| O que acontece | O que fazer |
|---|---|
| Erro sobre criptografia ou AES | A chave está errada ou incompleta. Confira se o `aes.txt` tem só a chave, começando com `0x`. Uma atualização do jogo pode tê-la mudado. |
| Erro sobre a Oodle | Coloque o `oo2core_9_win64.dll` ao lado do `retoc.exe`. |
| 0 arquivos extraídos | Confira o código do carro, as barras no filtro e se `$paks` aponta para a pasta `Paks`. |
| `only X of Y bytes` no conversor | O arquivo `.ubulk` está faltando ou incompleto. Extraia aquele carro de novo. |
| `pixel format ...` no conversor | Um formato que o script não conhece. Nenhum carro de oponente precisou de outro no nosso teste. |
| Mapas de normais vermelhos e verdes | É o esperado: eles guardam dois canais, e o terceiro é calculado a partir deles. |
| `cannot be written by this script` | Uma textura BC7 editada. Use o Unreal Editor para ela. |
| `unexpected layout` ou `does not match` no `png2tex.py` | Os três arquivos originais não são da mesma extração. Extraia aquele carro de novo. |
| O mod não faz nada no jogo | Confira se os três arquivos estão em `Paks\~mods`, têm o mesmo nome e terminam em `_P`, e se o caminho dentro de `mod` começa com `TokyoXtremeRacer`. |
