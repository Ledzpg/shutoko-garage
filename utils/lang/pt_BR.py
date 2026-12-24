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
    "TCS": "TCS", "ABS": "ABS",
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
    "Number, tens": "Número, dezenas", "Number, units": "Número, unidades", "Hyphen": "Hífen",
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
    "(worst case; the automatic 1st gear stays at {v} km/h or less)":
        "(pior caso; a 1ª marcha automática fica em até {v} km/h)",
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
    "(not used)": "(não usado)",
    "(automatic)": "(automática)",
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
    "No gear set inside these rules beats the current one (Speed Metric {before:.2f}; the best inside the rules is {after:.2f}). Nothing was changed. Try turning off 'Stay in recommended range' or 'Balanced', or widen the 1st gear speeds.":
        "Nenhum conjunto de marchas dentro destas regras supera o atual (Speed Metric {before:.2f}; o melhor dentro das regras é {after:.2f}). Nada foi alterado. Tente desligar 'Ficar na faixa recomendada' ou 'Equilibrado', ou ampliar as velocidades da 1ª marcha.",
    "Speed Metric {before:.2f} -> {after:.2f}{note}. Not saved until you press Apply Changes.":
        "Speed Metric {before:.2f} -> {after:.2f}{note}. Só será salvo quando você apertar Aplicar alterações.",
    "(lower, in exchange for a faster launch)": "(menor, em troca de uma largada mais rápida)",
    "Launch {start:g}-150 km/h: {before:.2f} s -> {after:.2f} s.":
        "Largada {start:g}-150 km/h: {before:.2f} s -> {after:.2f} s.",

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

    # ---- sugestões por sintoma ----
    "Driving symptoms": "Sintomas de pilotagem",
    "Pick what the car does wrong and how strong the correction should be. The editor proposes small changes to the settings below (not tested in the game). Nothing is written to the save until you press Save.":
        "Escolha o que o carro faz de errado e a intensidade da correção. O editor propõe pequenas mudanças nos ajustes abaixo (não testadas no jogo). Nada é gravado no save até você apertar Salvar.",
    "Slight": "Leve", "Moderate": "Moderada", "Strong": "Forte",
    "Suggest changes": "Sugerir mudanças",
    "Apply to the fields": "Aplicar nos campos",
    "Type valid numbers in the setting fields first.": "Digite números válidos nos campos de ajuste primeiro.",
    "Nothing to change: the values are already at the limit for this symptom, or this car has no setting that helps.":
        "Nada a mudar: os valores já estão no limite para esse sintoma, ou este carro não tem ajuste que ajude.",
    "Press 'Suggest changes' first.": "Aperte 'Sugerir mudanças' primeiro.",
    "{count} setting(s) changed in the fields. Press Save to write them to the game, or Undo to go back.":
        "{count} ajuste(s) alterado(s) nos campos. Aperte Salvar para gravar no jogo, ou Desfazer para voltar.",
    "Understeer on corner entry": "Subesterço na entrada",
    "Understeer in mid-corner": "Subesterço no meio da curva",
    "Understeer on corner exit (on power)": "Subesterço na saída (acelerando)",
    "Oversteer on corner entry": "Sobresterço na entrada",
    "Oversteer on corner exit (on power)": "Sobresterço na saída (acelerando)",
    "Wheelspin when accelerating": "Patinação ao acelerar",
    "Inside wheel spins in tight corners": "Roda interna patina (curva fechada)",
    "Rear steps out when braking": "Traseira sai ao frear",
    "Front locks or pushes when braking": "Dianteira trava ou empurra ao frear",
    "Too much body roll": "Rolagem demais da carroceria",
    "Too stiff: skips on bumps": "Duro demais: pula nas ondulações",
    "Bounces after bumps (floaty)": "Balança depois das ondulações (flutuando)",
    "Nose dives and rear squats": "Frente mergulha e traseira agacha",
    "Twitchy at high speed (Wangan)": "Nervoso em alta velocidade (Wangan)",
    "A softer front bar keeps more front grip while the car leans.": "Uma barra dianteira mais macia mantém mais aderência na frente enquanto o carro inclina.",
    "A stiffer rear bar lets the rear rotate sooner.": "Uma barra traseira mais dura deixa a traseira girar mais cedo.",
    "More front camber adds side force at the front tires.": "Mais cambagem na frente aumenta a força lateral dos pneus dianteiros.",
    "Less front braking while turning in stops the front from pushing.": "Menos freio na frente ao entrar na curva evita que a frente empurre.",
    "A rear LSD that locks less off the throttle lets the car turn in more freely.": "Um LSD traseiro que trava menos sem acelerar deixa o carro entrar na curva com mais liberdade.",
    "A softer front spring gives the front tires more grip over bumps.": "Uma mola dianteira mais macia dá mais aderência aos pneus da frente nas ondulações.",
    "Sending more torque to the rear helps the car rotate.": "Mandar mais torque para trás ajuda o carro a girar.",
    "A less locked front diff stops it pulling the nose straight.": "Um diferencial dianteiro menos travado evita que ele puxe a frente para a reta.",
    "A less locked rear diff lets the rear wheels turn at different speeds, so the car rotates.": "Um diferencial traseiro menos travado deixa as rodas de trás girarem em velocidades diferentes, e o carro gira.",
    "A softer rear bar keeps more rear grip while the car leans.": "Uma barra traseira mais macia mantém mais aderência atrás enquanto o carro inclina.",
    "A stiffer front bar moves the grip balance toward the rear.": "Uma barra dianteira mais dura passa o equilíbrio de aderência para trás.",
    "More rear camber adds side force at the rear tires.": "Mais cambagem atrás aumenta a força lateral dos pneus traseiros.",
    "Less rear braking keeps the rear planted.": "Menos freio atrás mantém a traseira firme.",
    "ABS stops the wheels from locking while you brake and turn.": "O ABS evita o travamento das rodas ao frear e virar.",
    "A rear LSD that also locks off the throttle (2 way) steadies the rear when you lift or brake.": "Um LSD traseiro que também trava sem acelerar (2 way) firma a traseira ao tirar o pé ou frear.",
    "A less locked rear diff makes the rear break away more gently.": "Um diferencial traseiro menos travado faz a traseira escapar de forma mais suave.",
    "Less pre-load in the rear diff softens the sudden grip loss.": "Menos pré-carga no diferencial traseiro suaviza a perda repentina de aderência.",
    "A softer rear spring helps the rear tires put the power down.": "Uma mola traseira mais macia ajuda os pneus de trás a passar a potência.",
    "Traction control keeps the driven wheels at the grip limit.": "O controle de tração mantém as rodas motrizes no limite de aderência.",
    "Sending more torque to the front takes load off the rear tires.": "Mandar mais torque para a frente alivia os pneus traseiros.",
    "A softer front spring helps the front tires put the power down.": "Uma mola dianteira mais macia ajuda os pneus da frente a passar a potência.",
    "More pre-load makes both front wheels pull together.": "Mais pré-carga faz as duas rodas da frente tracionarem juntas.",
    "More pre-load makes both rear wheels pull together.": "Mais pré-carga faz as duas rodas de trás tracionarem juntas.",
    "If it still spins, try a softer tire compound on the driven axle (Tires section).": "Se ainda patinar, experimente um composto de pneu mais macio no eixo motriz (seção Pneus).",
    "A more locked front diff sends torque to the wheel that still has grip.": "Um diferencial dianteiro mais travado manda torque para a roda que ainda tem aderência.",
    "A more locked rear diff sends torque to the wheel that still has grip.": "Um diferencial traseiro mais travado manda torque para a roda que ainda tem aderência.",
    "More lock also adds understeer in slow corners; go back one step if the car stops turning.": "Mais trava também aumenta o subesterço em curvas lentas; volte um passo se o carro parar de virar.",
    "Less rear braking sends more braking to the front and keeps the rear stable.": "Menos freio atrás manda mais frenagem para a frente e mantém a traseira estável.",
    "ABS stops the wheels from locking.": "O ABS evita o travamento das rodas.",
    "A rear LSD that locks off the throttle (2 way) steadies the rear under braking.": "Um LSD traseiro que trava sem acelerar (2 way) firma a traseira na frenagem.",
    "Less front braking leaves the front tires more grip to turn.": "Menos freio na frente deixa mais aderência para os pneus dianteiros virarem.",
    "A stiffer front spring limits nose dive, so the front load stays steadier.": "Uma mola dianteira mais dura limita o mergulho da frente, e a carga na frente fica mais constante.",
    "A stiffer spring reduces roll.": "Uma mola mais dura reduz a rolagem.",
    "A stiffer bar reduces roll.": "Uma barra mais dura reduz a rolagem.",
    "More damping slows the roll down.": "Mais amortecimento desacelera a rolagem.",
    "Front and rear change together, so the balance of the car stays the same.": "Frente e traseira mudam juntas, então o equilíbrio do carro continua o mesmo.",
    "A softer spring absorbs bumps better.": "Uma mola mais macia absorve melhor as ondulações.",
    "Less damping lets the wheel follow the road.": "Menos amortecimento deixa a roda seguir o piso.",
    "A little more ride height avoids bottoming out.": "Um pouco mais de altura evita raspar o fundo.",
    "More damping settles the body faster.": "Mais amortecimento acalma a carroceria mais rápido.",
    "More of the damping is applied while the suspension extends back.": "Mais amortecimento é aplicado enquanto a suspensão volta a estender.",
    "A stiffer spring limits the pitch movement.": "Uma mola mais dura limita o movimento de arfagem.",
    "More of the damping is applied while the suspension compresses.": "Mais amortecimento é aplicado enquanto a suspensão comprime.",
    "A stiffer rear bar makes the rear more settled in fast direction changes.": "Uma barra traseira mais dura deixa a traseira mais assentada nas trocas rápidas de direção.",
    "More damping calms the body in fast direction changes.": "Mais amortecimento acalma a carroceria nas trocas rápidas de direção.",
    "More pre-load keeps both rear wheels pulling together.": "Mais pré-carga mantém as duas rodas de trás tracionando juntas.",
    "Sending more torque to the front adds stability.": "Mandar mais torque para a frente aumenta a estabilidade.",
    "Toe is only visual in the game, so it is not part of this suggestion.": "A convergência (toe) é só visual no jogo, então não entra nesta sugestão.",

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
Inclina o topo do pneu (negativo = inclinado para dentro). O menu do jogo mostra este valor dividido por 10: save -30 = menu -3, permitido de -10 a +10.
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
Move a carroceria, negativo = mais baixo. O menu do jogo mostra este valor dividido por 10 (-5 a +5; save -30 = menu -3).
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
Move as rodas para dentro ou para fora. O menu do jogo mostra este valor dividido por 10 (0 a 10; save 100 = menu 10).
Muda principalmente o visual e a bitola; o efeito no comportamento não foi analisado.""".strip(),
    "TireCompound": """
Composto do pneu. Multiplicador de aderência com pneu novo: Soft x1,2, Medium x1,1, Hard x1,0.
As estimativas de largada e tração do editor usam esse valor.""".strip(),
    "TireSize": """
Valor do tamanho do pneu gravado no save (largura, perfil ou aro).
O menu oferece só os tamanhos que este carro aceita no jogo: aro de -2 a +2 polegadas do original (varia por carro), largura do original até o máximo do carro, em passos de 5 mm. O perfil não é escolhido: o jogo o recalcula para manter o raio externo original.""".strip(),
    "TirePulling": """
Estica o pneu (stretch). É o slider "Tire width" da tela de alinhamento do jogo, que só desce a partir de 0 (0 = normal, 60 = mais esticado): deixa o pneu mais estreito na roda, para o visual de pneu esticado. Também entra no cálculo do offset da roda (0,1 x pulling).
É principalmente um valor visual e de bitola; o efeito no comportamento não foi analisado.""".strip(),
    "BrakeDisc": """
Tamanho do disco de freio em % do disco original. O jogo limita pelo aro: de (aro original -2) / aro original até (aro atual +2) / aro original. Seu efeito não foi analisado.
No jogo, o calor do disco só muda o brilho e o chiado; não existe fade de freio, então um disco quente não freia menos.""".strip(),
    "Gear": """
Relação desta marcha. Número maior = marcha mais curta: mais aceleração e menor velocidade máxima nessa marcha.
A velocidade à direita é a máxima nesta marcha na rotação do limitador. A faixa clara do controle é a faixa recomendada pelo jogo.""".strip(),
    "FinalGear": """
Multiplica todas as marchas. Número maior encurta todas elas (acelera mais, velocidade máxima menor).
A faixa clara do controle é a faixa recomendada pelo jogo.""".strip(),
    "Reverse": "Relação da marcha ré. Não altera a aceleração nem a velocidade máxima para a frente. A velocidade à direita é a estimativa na rotação do limitador (o jogo não a mostra).",
}
