"""Português (Brasil). Chave = texto original em inglês usado no programa.

Para conferir o que ainda está sem tradução: python -I ferramentas/verificar_traducao.py <save.json>
"""

from utils import constants as C

STRINGS = {
    # ---- janela e abas ----
    "Tokyo Xtreme Racer - Save Editor": "Tokyo Xtreme Racer - Editor de Save",
    "Player Data": "Dados do jogador",
    "Vehicles List": "Lista de veículos",
    "Vehicle Upgrades": "Melhorias do veículo",
    "Vehicle Setup": "Ajustes do veículo",
    "Language: {name}": "Idioma: {name}",

    # ---- menu da esquerda ----
    "Open": "Abrir",
    "Save": "Salvar",
    "Save As...": "Salvar como...",
    "Apply Changes": "Aplicar alterações",
    "Patch...": "Patches...",
    "Remove Car": "Remover carro",
    "Add Car": "Adicionar carro",
    "Export Preset": "Exportar preset",
    "Import Preset": "Importar preset",
    "Credits": "Créditos",
    "Last selected:": "Último selecionado:",
    "(O)pen a save file... (CTRL+O)": "Abrir um arquivo de save... (CTRL+O)",
    "(S)ave current file (CTRL+S)": "Salvar o arquivo atual (CTRL+S)",
    "Save current file as... (CTRL+Shift+S)": "Salvar o arquivo atual como... (CTRL+Shift+S)",
    "Apply current edit": "Aplicar a edição atual",
    "Remove selected car from garage": "Remover o carro selecionado da garagem",
    "Add car into garage": "Adicionar um carro à garagem",
    "Export current selected car preset as file": "Exportar o preset do carro selecionado para um arquivo",
    "Import car preset file to current selected car": "Importar um arquivo de preset para o carro selecionado",

    # ---- mensagens ----
    "Save Complete": "Salvamento concluído",
    "All change(s) has been saved!": "Todas as alterações foram salvas!",
    "Warning!": "Atenção!",
    "Load save file first!": "Abra um arquivo de save primeiro!",
    "Nothing was applied.\n\n{err}": "Nada foi aplicado.\n\n{err}",
    "Car Preset Exported!": "Preset do carro exportado!",
    "#{id}-{name} Preset has been exported": "O preset de #{id}-{name} foi exportado",
    "Car Preset Imported!": "Preset do carro importado!",
    "Preset has been applied to #{id}-{name}": "O preset foi aplicado a #{id}-{name}",
    "Delete #{id} {name}": "Excluir #{id} {name}",
    "Are you sure to delete #{id} {name}?": "Tem certeza de que quer excluir #{id} {name}?",
    "Car removed!": "Carro removido!",
    "Car #{id} {name} has been removed": "O carro #{id} {name} foi removido",
    "Select Cars": "Selecionar carros",
    "Dealership": "Concessionária",
    "{added} car(s) unlocked in the dealership ({already} already available).":
        "{added} carro(s) desbloqueado(s) na concessionária ({already} já estava(m) disponível(is)).",
    "New Car": "Novo carro",
    "{count} car(s) added to your garage!": "{count} carro(s) adicionado(s) à sua garagem!",
    "Select Patches...": "Selecionar patches...",
    "Select appropriate patches for your save game:": "Selecione os patches adequados ao seu save:",
    "Unlock all cars": "Desbloquear todos os carros",
    "Unlock all vinyls and emblem": "Desbloquear todos os vinis e emblemas",
    "Force unlock Engine swaps and aura perk": "Forçar o desbloqueio de troca de motor e da vantagem de aura",
    "Fix for Betelguese and Kurosaki Bros rematch soft-lock":
        "Correção do travamento na revanche contra Betelguese e os Irmãos Kurosaki",
    "OK": "OK",
    "Cancel": "Cancelar",
    "Select Options": "Selecionar opções",
    "Select your options:": "Selecione as opções:",

    # ---- seletor de carros ----
    "Search chassis, owner code or driver:": "Buscar chassi, código do dono ou piloto:",
    "e.g. AE86, R35, KH": "ex.: AE86, R35, KH",
    "Other chassis code (modded cars):": "Outro código de chassi (carros modificados):",
    "type a code not in the list": "digite um código que não está na lista",
    "Add to garage": "Adicionar à garagem",
    "Unlock in dealership": "Desbloquear na concessionária",
    "{picked} selected / {total} known cars": "{picked} selecionado(s) / {total} carros conhecidos",
    "(in garage)": "(na garagem)",

    # ---- estatísticas e dados do jogador ----
    "Player Stats": "Estatísticas do jogador",
    "Max CP": "CP máximo", "CP": "CP", "Accumulated CP": "CP acumulado", "BP": "BP",
    "Win": "Vitórias", "Loss": "Derrotas", "Draw": "Empates", "Win Streak": "Sequência de vitórias",
    "Total Mileage": "Quilometragem total", "Day": "Dia", "Garage Size": "Tamanho da garagem",
    "Owned Cars": "Carros possuídos",
    "Max CP:": "CP máximo:", "CP:": "CP:", "Accumulated CP:": "CP acumulado:", "BP:": "BP:",
    "Win:": "Vitórias:", "Loss:": "Derrotas:", "Draw:": "Empates:", "Win Streak:": "Sequência de vitórias:",
    "Total Mileage:": "Quilometragem total:", "Day:": "Dia:", "Garage Size:": "Tamanho da garagem:",

    # ---- melhorias do veículo ----
    "Chassis Code": "Código do chassi", "Engine Swap": "Troca de motor", "Aura": "Aura",
    "Power Unit": "Motor (Power Unit)", "Intake": "Admissão", "Exhaust": "Escape",
    "Transmission": "Transmissão", "Clutch": "Embreagem", "Suspension": "Suspensão", "Brake": "Freio",
    "Body": "Carroceria", "Front Tires": "Pneus dianteiros", "Rear Tires": "Pneus traseiros",
    "LSD": "LSD", "Nitro": "Nitro", "Mileages (km)": "Quilometragem (km)",
    "Chassis Code:": "Código do chassi:", "Engine Swap:": "Troca de motor:", "Aura:": "Aura:",
    "Power Unit:": "Motor (Power Unit):", "Intake:": "Admissão:", "Exhaust:": "Escape:",
    "Transmission:": "Transmissão:", "Clutch:": "Embreagem:", "Suspension:": "Suspensão:",
    "Brake:": "Freio:", "Body:": "Carroceria:", "Front Tires:": "Pneus dianteiros:",
    "Rear Tires:": "Pneus traseiros:", "LSD:": "LSD:", "Nitro:": "Nitro:", "Mileages (km):": "Quilometragem (km):",
    "Vehicle's Chassis Code/ID. Used for body swap.\nCheck repository wiki for valid internal IDs/Chassis code.":
        "Código/ID do chassi do veículo. Usado para trocar a carroceria.\nConsulte a wiki do repositório para ver os IDs internos/códigos de chassi válidos.",
    "Vehicle's Engine.\nTo revert into original Engine, rename it as None, or same as Chassis code.\nCheck repository wiki for valid Engine code.":
        "Motor do veículo.\nPara voltar ao motor original, escreva None ou o mesmo código do chassi.\nConsulte a wiki do repositório para ver os códigos de motor válidos.",
    "Vehicle's Aura.\nCheck repository wiki for valid Aura ID.":
        "Aura do veículo.\nConsulte a wiki do repositório para ver os IDs de aura válidos.",
    "Your vehicle mileages.\nShould write the decimal using period/dot (.)":
        "Quilometragem do veículo.\nUse ponto (.) como separador decimal.",

    # ---- lista e seletor ----
    "Load Save File First!": "Abra um arquivo de save primeiro!",
    "Select a car in 'Vehicles List' first.": "Selecione um carro em 'Lista de veículos' primeiro.",
    "Vehicle": "Veículo",
    "Select a car": "Selecione um carro",
    "Open a save first": "Abra um save primeiro",

    # ---- seções do formulário ----
    "Tune profiles (C1 / Wangan)": "Perfis de ajuste (C1 / Wangan)",
    "Gearing": "Marchas",
    "Number of gears: {count} (cannot be changed)": "Número de marchas: {count} (não pode ser alterado)",
    "Alignment": "Alinhamento",
    "Wheel offset": "Offset das rodas",
    "Brakes and aids": "Freios e auxílios",
    "Differential (LSD)": "Diferencial (LSD)",
    "Tires": "Pneus",
    "Brake discs": "Discos de freio",
    "Paint": "Pintura",
    "License plate": "Placa",

    # ---- campos ----
    "Gear {n}": "Marcha {n}",
    "Final gear": "Marcha final",
    "Reverse gear": "Marcha ré",
    "Camber front": "Cambagem dianteira", "Camber rear": "Cambagem traseira",
    "Toe front": "Convergência dianteira", "Toe rear": "Convergência traseira",
    "Spring front": "Mola dianteira", "Spring rear": "Mola traseira",
    "Damper front": "Amortecedor dianteiro", "Damper rear": "Amortecedor traseiro",
    "Damper balance front": "Balanço do amortecedor diant.", "Damper balance rear": "Balanço do amortecedor tras.",
    "Stabilizer front": "Estabilizadora dianteira", "Stabilizer rear": "Estabilizadora traseira",
    "Ride height front": "Altura dianteira", "Ride height rear": "Altura traseira",
    "Downforce": "Downforce",
    "Offset front": "Offset dianteiro", "Offset rear": "Offset traseiro",
    "Brake balance front": "Balanço de freio diant.", "Brake balance rear": "Balanço de freio tras.",
    "Traction control": "Controle de tração",
    "TCS (0/1)": "TCS (0/1)", "ABS (0/1)": "ABS (0/1)",
    "LSD front initial torque": "LSD diant.: torque inicial", "LSD front ratio": "LSD diant.: razão",
    "LSD front type": "LSD diant.: tipo",
    "LSD center initial torque": "LSD central: torque inicial", "LSD center ratio": "LSD central: razão",
    "LSD rear initial torque": "LSD tras.: torque inicial", "LSD rear ratio": "LSD tras.: razão",
    "LSD rear type": "LSD tras.: tipo",
    "Torque balance (front/rear)": "Distribuição de torque (diant./tras.)",
    "Front tire compound": "Composto do pneu dianteiro", "Rear tire compound": "Composto do pneu traseiro",
    "Front width": "Largura dianteira", "Rear width": "Largura traseira",
    "Front aspect ratio": "Perfil dianteiro", "Rear aspect ratio": "Perfil traseiro",
    "Front rim (inch)": "Aro dianteiro (pol.)", "Rear rim (inch)": "Aro traseiro (pol.)",
    "Front pulling": "Pulling dianteiro", "Rear pulling": "Pulling traseiro",
    "Front rotor scale": "Escala do disco diant.", "Rear rotor scale": "Escala do disco tras.",
    "Front caliper angle": "Ângulo da pinça diant.", "Rear caliper angle": "Ângulo da pinça tras.",
    "Use factory color (turn off to use the custom colors below)":
        "Usar a cor de fábrica (desligue para usar as cores personalizadas abaixo)",
    "Factory body color index": "Índice da cor de fábrica da carroceria",
    "Factory sub color index (-1 = none)": "Índice da cor de fábrica secundária (-1 = nenhuma)",
    "Custom main color": "Cor principal personalizada", "Custom sub color": "Cor secundária personalizada",
    "Custom main color: enabled": "Cor principal personalizada: ativada",
    "Custom sub color: enabled": "Cor secundária personalizada: ativada",
    "Custom main color: metallic (0-1)": "Cor principal personalizada: metálico (0-1)",
    "Custom sub color: metallic (0-1)": "Cor secundária personalizada: metálico (0-1)",
    "Custom main color: matte (0-1)": "Cor principal personalizada: fosco (0-1)",
    "Custom sub color: matte (0-1)": "Cor secundária personalizada: fosco (0-1)",
    "Pick": "Escolher",
    "Area": "Região",
    "Plate category": "Categoria da placa", "Place name index": "Índice do nome da cidade",
    "Class number, hundreds": "Número de classe, centenas", "Class number, tens": "Número de classe, dezenas",
    "Class number, units": "Número de classe, unidades", "Hiragana/letter index": "Índice do hiragana/letra",
    "Number, thousands": "Número, milhares", "Number, hundreds": "Número, centenas",
    "Number, tens": "Número, dezenas", "Number, units": "Número, unidades", "Hyphen (0/1)": "Hífen (0/1)",
    "The game's own limits for these values are not checked here.\nKeep values close to what the game menus allow.\nUse Apply (or Save) to write the changes.":
        "Os limites do próprio jogo para esses valores não são verificados aqui.\nMantenha os valores próximos do que os menus do jogo permitem.\nUse Aplicar (ou Salvar) para gravar as alterações.",

    # ---- desempenho estimado ----
    "Estimated performance": "Desempenho estimado",
    "Speed Metric: {value:.2f}": "Speed Metric: {value:.2f}",
    "Top speed: {v} km/h": "Velocidade máxima: {v} km/h",
    "Weight: {kg} kg   0-150: {time}": "Peso: {kg} kg   0-150: {time}",
    "never": "nunca",
    "Rolling start {start}-150: {time:.1f} s": "Largada rolando {start}-150: {time:.1f} s",
    "(nitro: {time:.1f} s, lasts {last:.0f} s)": "(nitro: {time:.1f} s, dura {last:.0f} s)",
    "Start: gear {gear}, {rpm:.0f} rpm": "Largada: marcha {gear}, {rpm:.0f} rpm",
    ", turbo {bar:.2f} bar": ", turbo {bar:.2f} bar",
    "Turbo lag costs {time:.1f} s here": "O atraso do turbo custa {time:.1f} s aqui",
    "Traction limited until {v} km/h{suffix}": "Tração limitada até {v} km/h{suffix}",
    "(TCS off)": "(TCS desligado)",
    "Traction limited until {v} km/h (at full boost)": "Tração limitada até {v} km/h (com turbo cheio)",
    "Grip min 1st gear: ~{v} km/h ({drive}, {front}/{rear}, TCS {tcs})":
        "Aderência mín. da 1ª marcha: ~{v} km/h ({drive}, {front}/{rear}, TCS {tcs})",
    "on": "ligado", "off": "desligado",
    "Limit {cap:g}: over by {gap:.2f}": "Limite {cap:g}: {gap:.2f} acima",
    "Limit {cap:g}: OK ({gap:.2f} below)": "Limite {cap:g}: OK ({gap:.2f} abaixo)",
    "Warning: gear {b} is higher than gear {a}": "Aviso: a relação da marcha {b} é maior que a da marcha {a}",
    "Some ratios are outside the game's recommended range (orange)":
        "Algumas relações estão fora da faixa recomendada pelo jogo (laranja)",
    "(estimate, may differ slightly)": "(estimativa; pode diferir um pouco)",
    "Not available": "Indisponível",
    "Not available for this car.": "Indisponível para este carro.",
    "Not available: this car has an engine swap.": "Indisponível: este carro tem troca de motor.",
    "(type valid numbers in the gear fields)": "(digite números válidos nos campos das marchas)",
    "(gear ratios must be greater than zero)": "(as relações de marcha devem ser maiores que zero)",

    # ---- otimizador ----
    "Find best gear ratios": "Buscar melhores relações de marcha",
    "Stay in recommended range": "Ficar na faixa recomendada",
    "Balanced (even steps, good launch)": "Equilibrado (saltos uniformes, boa largada)",
    "Auto 1st gear from tire grip": "1ª marcha automática pela aderência",
    "1st gear top speed (km/h):": "Velocidade máx. da 1ª marcha (km/h):",
    "to": "até",
    "Max Speed Metric (empty = no limit):": "Speed Metric máximo (vazio = sem limite):",
    "Rolling start speed (km/h):": "Velocidade da largada rolando (km/h):",
    "Type valid numbers in the gear fields first.": "Digite números válidos nos campos das marchas primeiro.",
    "Check the 1st gear speeds (lowest first) and the rolling start speed (below 150).":
        "Confira as velocidades da 1ª marcha (a menor primeiro) e a velocidade da largada rolando (abaixo de 150).",
    "Max Speed Metric: type a number, or leave it empty for no limit.":
        "Speed Metric máximo: digite um número ou deixe vazio para não limitar.",
    "Searching... (a few seconds)": "Buscando... (alguns segundos)",
    "Could not find gears that fit these rules. Try a wider 1st gear speed range or turn off 'Stay in recommended range'.":
        "Não foi possível achar marchas que sigam essas regras. Tente uma faixa maior de velocidade da 1ª marcha ou desligue 'Ficar na faixa recomendada'.",
    "(stopped early)": "(interrompido antes)",
    "Could not get under the Speed Metric limit with gear ratios alone (closest found).":
        "Não foi possível ficar abaixo do limite de Speed Metric só com as marchas (melhor resultado encontrado).",
    "The recommended range could not give that 1st gear, so the full slider range was used.":
        "A faixa recomendada não permitia essa 1ª marcha, então foi usada a faixa completa dos controles.",
    "Speed Metric {before:.2f} -> {after:.2f}{note}. Not saved until you press Apply Changes.":
        "Speed Metric {before:.2f} -> {after:.2f}{note}. Só será salvo quando você apertar Aplicar alterações.",

    # ---- perfis ----
    "Use C1": "Usar C1", "Use Wangan": "Usar Wangan",
    "Save current": "Salvar atual", "Suggested": "Sugerido",
    "Include gear ratios when saving": "Incluir as marchas ao salvar",
    "Undo": "Desfazer",
    "Profiles are saved per car model in perfis_setup.json (next to the program). Use fills the fields below; press Save to write it to the game. Suggested values come from the car's physics and are not tested in the game; toe and torque balance are left as they are. Hover over a setting name below for an explanation of what it does.":
        "Os perfis são salvos por modelo de carro em perfis_setup.json (ao lado do programa). 'Usar' preenche os campos abaixo; aperte Salvar para gravar no jogo. Os valores sugeridos vêm da física do carro e não foram testados no jogo; a convergência (toe) e a distribuição de torque não são alteradas. Passe o mouse sobre o nome de um ajuste abaixo para ver o que ele faz.",
    "Tune profiles": "Perfis de ajuste",
    "Replace the saved {name} profile of {code}?": "Substituir o perfil {name} salvo de {code}?",
    "Could not write {path}\n\n{err}": "Não foi possível gravar {path}\n\n{err}",
    "Cannot save: this car is not recognized or a value is not a number.":
        "Não foi possível salvar: o carro não foi reconhecido ou algum valor não é um número.",
    "Cannot save: type valid numbers in the gear fields first.":
        "Não foi possível salvar: digite números válidos nos campos das marchas primeiro.",
    "Saved the current values as {name}{extra}.": "Valores atuais salvos como {name}{extra}.",
    "(with gear ratios)": "(com as marchas)",
    "No {name} profile saved for this car yet. Set the car up and press 'Save current', or try 'Suggested'.":
        "Ainda não há perfil {name} salvo para este carro. Ajuste o carro e aperte 'Salvar atual', ou experimente 'Sugerido'.",
    "{name} loaded.{note} Press Save to write it to the game.":
        "{name} carregado.{note} Aperte Salvar para gravar no jogo.",
    "Gear ratios were not loaded (different number of gears).":
        "As marchas não foram carregadas (número de marchas diferente).",
    "There are no suggested values for this car.": "Não há valores sugeridos para este carro.",
    "Suggested {name} values loaded (not tested in the game). Use 'Save current' to keep them as your profile, or Save to write them.":
        "Valores sugeridos de {name} carregados (não testados no jogo). Use 'Salvar atual' para guardá-los como seu perfil, ou Salvar para gravá-los.",
    "Nothing to undo.": "Nada para desfazer.",
    "Previous values restored.": "Valores anteriores restaurados.",
    "This car is not recognized, so profiles are not available.":
        "Este carro não foi reconhecido, então os perfis não estão disponíveis.",
    "none yet": "nenhum ainda",
    "{code}: saved profiles: {have}. ": "{code}: perfis salvos: {have}. ",
    "Current values = {names}.": "Os valores atuais = {names}.",
    "and": "e",
    "Current values do not match a saved profile.": "Os valores atuais não correspondem a nenhum perfil salvo.",

    # ---- erros de validação ----
    "{label}: '{value}' is not a whole number": "{label}: '{value}' não é um número inteiro",
    "{label}: '{value}' is not a number": "{label}: '{value}' não é um número",
    "{label} cannot be negative": "{label} não pode ser negativo",
    "Gear ratios must be greater than 0": "As relações de marcha devem ser maiores que 0",
    "Plate area '{area}' is not a game area": "A região de placa '{area}' não existe no jogo",
    "Body color": "Cor da carroceria", "Sub color": "Cor secundária",
    "main metallic": "metálico principal", "sub metallic": "metálico secundário",
    "main matte": "fosco principal", "sub matte": "fosco secundário",
    "Metallic and matte must be between 0 and 1": "Metálico e fosco devem estar entre 0 e 1",
    "Unknown tire type '{type}'": "Tipo de pneu desconhecido '{type}'",
    "Front tire width": "Largura do pneu dianteiro", "Rear tire width": "Largura do pneu traseiro",
    "Front tire aspect ratio": "Perfil do pneu dianteiro", "Rear tire aspect ratio": "Perfil do pneu traseiro",
    "Front tire rim (inch)": "Aro do pneu dianteiro (pol.)", "Rear tire rim (inch)": "Aro do pneu traseiro (pol.)",
    "Front tire pulling": "Pulling do pneu dianteiro", "Rear tire pulling": "Pulling do pneu traseiro",
    "Front brake rotor scale": "Escala do disco dianteiro", "Rear brake rotor scale": "Escala do disco traseiro",
    "Front brake caliper angle": "Ângulo da pinça dianteira", "Rear brake caliper angle": "Ângulo da pinça traseira",
    "The number of gears cannot be changed": "O número de marchas não pode ser alterado",
    "Color must look like #RRGGBB": "A cor deve ter o formato #RRGGBB",

    # ---- avisos nas explicações ----
    "No effect in the game.": "Sem efeito no jogo.",
    "Mostly cosmetic.": "Quase só visual.",

    # ---- dicas dos dados do jogador (textos do próprio constants.py) ----
    C.STR_TT_MAXCP: """
Soma do dinheiro que você pode guardar na carteira. As estatísticas da garagem não mostram \
o valor editado (elas dependem da vantagem de carteira atual), mas o valor editado \
funciona normalmente.\n
O valor máximo é 2^63-1.
Recomendo limitar a 1.000.000.000.000.000
""",
    C.STR_TT_CP: """
Seu dinheiro atual na carteira.\n
O valor máximo é 2^63-1.
Recomendo limitar a 1.000.000.000.000.000
""",
    C.STR_TT_ACCP: """
Soma do dinheiro que você ganhou durante toda a carreira.\n
O valor máximo é 2^63-1.
Recomendo limitar a 1.000.000.000.000.000
""",
    C.STR_TT_BP: """
Seus pontos de vantagem (perk) atuais.\n
Na prática o máximo é 2^16-1, mas a tela só mostra até 999
""",
    C.STR_TT_WIN: """
Total de vitórias na carreira.\n
Você pode editar para qualquer valor.
""",
    C.STR_TT_LOSS: """
Total de derrotas na carreira.\n
Você pode editar para qualquer valor.
""",
    C.STR_TT_DRAW: """
Total de empates na carreira.\n
Você pode editar para qualquer valor.
""",
    C.STR_TT_WSTRK: """
Maior sequência de vitórias na carreira.\n
Você pode editar para qualquer valor.
""",
    C.STR_TT_TMIL: """
Sua quilometragem total na carreira.\n
Use ponto (.) como separador decimal.
""",
    C.STR_TT_DAY: """
Número de dias que passaram na carreira.\n
Você pode editar para qualquer valor.
""",
    C.STR_TT_GRGSIZE: """
Número máximo de carros que a garagem comporta.\n
Você pode editar para qualquer valor.
""",
}

# Explicações dos campos (chave = nome-base do ajuste, ver utils/setting_help.py)
HELP = {
    "Camber": """
Inclina o topo do pneu (negativo = inclinado para dentro; o menu mostra este valor dividido por 10).
Na física do jogo ele soma uma força lateral nas curvas (camber thrust) que cresce com o ângulo e com a carga sobre o pneu.
Mais negativo: mais força em curva naquele eixo.
Menos negativo: menos dessa força; o código não mostra efeito direto na frenagem nem na tração.
A cambagem traseira costuma ser menor que a dianteira para ter tração (conselho comum).""".strip(),
    "Toe": """
Só visual, até onde o código do jogo mostra: gira os modelos das rodas, mas a física do pneu nunca lê o valor.
Positivo = convergência (toe-in), negativo = divergência (toe-out). Não espere mudança de comportamento.""".strip(),
    "Spring": """
Rigidez da mola: taxa = (valor + 5) x 0,1 da mola base do carro.
Maior: mais dura, menos rolagem e arfagem, resposta mais rápida, mas as irregularidades chegam mais fortes à carroceria.
Menor: mais macia, mais rolagem e mergulho, mais transferência de peso. Trabalha junto com o amortecedor.""".strip(),
    "Dumper": """
Força do amortecedor: (valor + 15) / 30 do máximo.
Maior: os movimentos da carroceria se acalmam mais rápido e o carro fica mais firme.
Menor: mais macio, mas a carroceria continua balançando depois de irregularidades.""".strip(),
    "DumperBalance": """
Como a força do amortecedor é dividida entre retorno (a suspensão estendendo) e compressão: o valor em % vai para o retorno, o resto para a compressão. 50 = igual.
Acima de 50: mais controle quando a suspensão estende (depois de ondulações, quando a roda perde carga).
Abaixo de 50: mais resistência quando a suspensão comprime (ondulações, carga nas curvas e frenagens).""".strip(),
    "Stabilizer": """
Barra estabilizadora: de 1x a 3x a rigidez base do carro.
Mais dura em um eixo: menos rolagem da carroceria, e esse eixo perde aderência mais cedo nas curvas.
Dianteira dura = mais subesterço; traseira dura = mais sobresterço.""".strip(),
    "RideHeight": """
Move a carroceria: valor x 0,02 do deslocamento, negativo = mais baixo (o menu mostra este valor dividido por 10).
O jogo aplica isso na geometria da suspensão; quanto isso muda o comportamento não foi analisado.
Conselho comum: baixo para estabilidade em alta velocidade, um pouco mais alto se o carro raspar nas ondulações.""".strip(),
    "Downforce": "O jogo ignora este valor. O downforce real vem dos dados do carro e da peça de carroceria.",
    "TorqueBalane": """
Só para tração integral. Porcentagem do torque enviada ao eixo TRASEIRO; o menu mostra dianteira:traseira (20 = 80:20).
Mais atrás: o carro gira mais com potência. Mais na frente: mais estável, tende ao subesterço.
Os carros com ATTESA E-TS partem dessa distribuição e mandam torque para a frente quando a traseira escorrega; os carros com DCCD e ACD são controlados pelo próprio sistema sob potência.""".strip(),
    "LSDInitialTorque": """
Pré-carga do diferencial, 0-10 (0% a 50%): o travamento que sempre existe, mesmo sem torque.
Maior: o diferencial trava mais cedo e mais forte com pequenas diferenças de rotação entre as rodas.
Atenção: em carros 2WD, 0 aqui faz o jogo nem criar o LSD, mesmo com Razão 10.""".strip(),
    "LSDRatio": """
Quanto o diferencial pode travar, 0-10 (0% a 100% do travamento máximo).
Maior: travamento mais forte quando as rodas giram em velocidades diferentes, o que dá mais tração na saída e mais resistência para virar.""".strip(),
    "LSDType": """
Quando o diferencial trava.
1 way: só sob aceleração.
1.5 way: sob aceleração, e cerca de metade disso ao tirar o pé ou frear.
2 way: igual nos dois sentidos (mais estável ao tirar o pé e frear, mas mais subesterço na entrada de curva; conselho comum).""".strip(),
    "LSDCenter": """
Diferencial central (só carros de tração integral com LSD central comum).
Pré-carga e razão funcionam como no LSD dianteiro e traseiro. Carros com ATTESA E-TS, DCCD e ACD usam um controlador e ignoram esses dois valores.""".strip(),
    "BrakeBalane": """
Força de frenagem neste eixo: 0 = total, -10 = 60% (o jogo interpola de 0,6 a 1,0).
Reduzir a traseira manda mais frenagem para a frente (estável, mas a frente pode travar ou empurrar).
Reduzir a dianteira manda mais para trás (o carro gira, mas a traseira pode travar).""".strip(),
    "TractionControl": "O jogo nunca lê este controle. Só o interruptor TCS abaixo tem efeito.",
    "TCS": """
Interruptor do controle de tração (1 = ligado).
Ligado: quando um pneu tracionado patina, a força de tração é mantida no limite de aderência, e o acelerador é reduzido quando duas ou mais rodas tracionadas escorregam.
Desligado: um pneu que escorrega perde a força longitudinal e lateral naquele quadro, então a patinação prejudica a aceleração e também as curvas.""".strip(),
    "ABS": """
Interruptor do ABS (1 = ligado).
Ligado: ao frear acima de cerca de 7 km/h, o jogo limita a frenagem a 80% da aderência do pneu para as rodas não travarem por completo.""".strip(),
    "Offset": """
Move as rodas para dentro ou para fora (0-100 = 0% a 100% do offset máximo).
Muda principalmente o visual e a bitola; o efeito no comportamento não foi analisado.""".strip(),
    "TireCompound": """
Composto do pneu. Multiplicador de aderência com pneu novo: Soft x1,2, Medium x1,1, Hard x1,0.
As estimativas de largada e tração do editor usam esse valor.""".strip(),
    "TireSize": """
Valor do tamanho do pneu gravado no save (largura, perfil ou aro).
O jogo toma o tamanho físico do pneu do carro e das peças de pneu; o que este campo muda não foi analisado. Mantenha perto do que os menus do jogo permitem.""".strip(),
    "TirePulling": """
Quanto o pneu fica para fora da roda; entra no cálculo do offset da roda (0,1 x pulling).
É principalmente um valor visual e de bitola; o efeito no comportamento não foi analisado.""".strip(),
    "BrakeDisc": """
Ajuste do disco de freio gravado no save. Seu efeito não foi analisado.
No jogo, o calor do disco só muda o brilho e o chiado; não existe fade de freio, então um disco quente não freia menos.""".strip(),
    "Gear": """
Relação desta marcha. Número maior = marcha mais curta: mais aceleração e menor velocidade máxima nessa marcha.
A velocidade à direita é a máxima nesta marcha na rotação do limitador. A faixa clara do controle é a faixa recomendada pelo jogo.""".strip(),
    "FinalGear": """
Multiplica todas as marchas. Número maior encurta todas elas (acelera mais, velocidade máxima menor).
A faixa clara do controle é a faixa recomendada pelo jogo.""".strip(),
    "Reverse": "Relação da marcha ré. Não altera a aceleração nem a velocidade máxima para a frente. A velocidade à direita é a estimativa na rotação do limitador (o jogo não a mostra).",
}
