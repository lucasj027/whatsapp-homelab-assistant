import os
import re
import unicodedata

import httpx
from fastmcp import FastMCP


HA_URL = os.getenv("HA_URL", "").rstrip("/")
HA_TOKEN = os.getenv("HA_TOKEN", "")
ALEXA_NOTIFY_ENTITY = os.getenv("ALEXA_NOTIFY_ENTITY", "notify.alexa_media")

mcp = FastMCP("Casa")


# Replace these sample entity IDs with the entities from your Home Assistant.
DISPOSITIVOS = {
    "quarto": {
        "luz_cama": {
            "nome": "Luz da cama",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "light.bed_light",
            "domain": "light",
            "permite_cor": True,
            "permite_brilho": True,
            "aliases": ["luz da cama", "lampada da cama", "lampada cama"],
        },
        "luz_porta": {
            "nome": "Luz da porta",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "light.door_light",
            "domain": "light",
            "permite_cor": True,
            "permite_brilho": True,
            "aliases": ["luz da porta", "lampada da porta", "lampada porta"],
        },
        "ventilador": {
            "nome": "Ventilador",
            "categoria": "equipamento",
            "desligar_global": True,
            "entity_id": "switch.bedroom_fan",
            "domain": "switch",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": ["ventilador do quarto"],
        },
    },
    "sala": {
        "luz": {
            "nome": "Luz da sala",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "light.living_room_light",
            "domain": "light",
            "permite_cor": True,
            "permite_brilho": True,
            "aliases": ["luz sala", "luz da sala", "lampada sala", "lampada da sala"],
        },
        "ponto_luz": {
            "nome": "Ponto de luz da sala/cozinha",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "switch.living_room_light_point",
            "domain": "switch",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": ["ponto de luz", "ponto luz", "ponto de luz sala cozinha"],
        },
        "tomada": {
            "nome": "Tomada da sala/cozinha",
            "categoria": "tomada",
            "desligar_global": True,
            "entity_id": "switch.living_room_outlet",
            "domain": "switch",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": [
                "tomada",
                "tomada da sala",
                "tomada sala",
                "tomada da cozinha",
                "tomada cozinha",
                "tomada sala cozinha",
                "tomada da sala cozinha",
            ],
        },
        "tv": {
            "nome": "TV da sala",
            "categoria": "equipamento",
            "desligar_global": True,
            "entity_id": "media_player.living_room_roku_tv",
            "domain": "media_player",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": [
                "tv",
                "televisao",
                "televisão",
                "tv da sala",
                "televisao da sala",
                "televisão da sala",
                "roku",
                "roku tv",
            ],
        },
    },
    "cozinha": {
        "luz": {
            "nome": "Luz da cozinha",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "switch.kitchen_light",
            "domain": "switch",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": ["luz cozinha", "luz da cozinha"],
        },
        "bancada": {
            "nome": "Luz da bancada",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "switch.countertop_light",
            "domain": "switch",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": ["bancada", "luz bancada", "luz da bancada"],
        },
    },
    "quarto_2": {
        "luz": {
            "nome": "Luz do quarto 2",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "switch.second_bedroom_light",
            "domain": "switch",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": ["luz quarto 2", "luz do quarto 2"],
        },
    },
    "circulacao": {
        "corredor": {
            "nome": "Luz do corredor",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "switch.hallway_light",
            "domain": "switch",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": ["corredor", "luz corredor", "luz do corredor"],
        },
        "escada": {
            "nome": "Luz da escada",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "switch.stairs_light",
            "domain": "switch",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": ["escada", "luz escada", "luz da escada"],
        },
    },
    "garagem": {
        "tanque": {
            "nome": "Luz do tanque",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "switch.laundry_light",
            "domain": "switch",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": ["tanque", "luz tanque", "luz do tanque"],
        },
        "escada": {
            "nome": "Luz da escada da garagem",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "switch.garage_stairs_light",
            "domain": "switch",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": ["escada garagem", "escada da garagem", "luz da escada da garagem"],
        },
        "portao": {
            "nome": "Luz do portão",
            "categoria": "luz",
            "desligar_global": True,
            "entity_id": "switch.gate_light",
            "domain": "switch",
            "permite_cor": False,
            "permite_brilho": False,
            "aliases": ["portao", "luz portao", "luz do portao"],
        },
    },
}


COMODOS_ALIASES = {
    "quarto": "quarto",
    "sala": "sala",
    "cozinha": "cozinha",
    "quarto_2": "quarto_2",
    "quarto2": "quarto_2",
    "circulacao": "circulacao",
    "garagem": "garagem",
}


CORES = {
    "vermelho": [255, 0, 0],
    "verde": [0, 255, 0],
    "azul": [0, 0, 255],
    "amarelo": [255, 255, 0],
    "roxo": [128, 0, 128],
    "rosa": [255, 105, 180],
    "laranja": [255, 165, 0],
    "ciano": [0, 255, 255],
}


BRANCOS = {
    "branco": 6500,
    "branca": 6500,
    "branco_frio": 6500,
    "branca_fria": 6500,
    "branco_neutro": 4000,
    "branca_neutra": 4000,
    "branco_quente": 2700,
    "branca_quente": 2700,
}


SENSORES_CELULAR = {
    "bateria": {"entity_id": "sensor.phone_battery_level", "nome": "Bateria"},
    "carregamento": {"entity_id": "sensor.phone_battery_state", "nome": "Estado da bateria"},
    "wifi": {"entity_id": "sensor.phone_ssid", "nome": "Wi-Fi"},
    "conexao": {"entity_id": "sensor.phone_connection_type", "nome": "Tipo de conexão"},
    "armazenamento": {"entity_id": "sensor.phone_storage", "nome": "Armazenamento"},
    "localizacao": {"entity_id": "sensor.phone_geocoded_location", "nome": "Localização"},
    "presenca": {"entity_id": "device_tracker.phone", "nome": "Presença"},
}


TV_ROKU = {
    "media_player": "media_player.living_room_roku_tv",
    "remote": "remote.living_room_roku_tv",
    "canal": "select.living_room_roku_tv_channel",
    "aplicacao_ativa": "sensor.living_room_roku_tv_active_app",
}


def normalizar(valor: str) -> str:
    valor = unicodedata.normalize("NFKD", str(valor))
    valor = "".join(c for c in valor if not unicodedata.combining(c))
    valor = valor.lower().strip()
    valor = re.sub(r"[^a-z0-9]+", "_", valor)
    return valor.strip("_")


def obter_dispositivo(comodo: str, dispositivo: str):
    comodo_normalizado = normalizar(comodo)
    comodo_chave = COMODOS_ALIASES.get(comodo_normalizado, comodo_normalizado)

    if comodo_chave not in DISPOSITIVOS:
        raise ValueError(f"Cômodo não encontrado: {comodo}")

    dispositivo_normalizado = normalizar(dispositivo)

    for chave, item in DISPOSITIVOS[comodo_chave].items():
        candidatos = [chave, item["nome"], *item.get("aliases", [])]
        if dispositivo_normalizado in {normalizar(x) for x in candidatos}:
            return comodo_chave, chave, item

    disponiveis = ", ".join(DISPOSITIVOS[comodo_chave].keys())
    raise ValueError(
        f"Dispositivo não encontrado no cômodo {comodo_chave}: {dispositivo}. "
        f"Disponíveis: {disponiveis}"
    )


async def ha_request(method: str, endpoint: str, json_data: dict | None = None):
    if not HA_URL:
        raise RuntimeError("HA_URL não configurada.")

    if not HA_TOKEN:
        raise RuntimeError("HA_TOKEN não configurado.")

    headers = {
        "Authorization": f"Bearer {HA_TOKEN}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            response = await client.request(
                method,
                f"{HA_URL}{endpoint}",
                headers=headers,
                json=json_data,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"Home Assistant retornou HTTP {exc.response.status_code} para {endpoint}."
            ) from exc
        except httpx.HTTPError as exc:
            raise RuntimeError(f"Falha ao conectar ao Home Assistant: {exc}") from exc

        if response.content:
            return response.json()

        return None


@mcp.tool()
async def controlar_dispositivo(
    comodo: str,
    dispositivo: str,
    acao: str,
    brilho: int | None = None,
    cor: str | None = None,
) -> dict:
    """
    Liga, desliga ou configura um dispositivo da casa.

    Cômodos e dispositivos:
    - quarto: luz_cama, luz_porta, ventilador
    - sala: luz, ponto_luz, tomada, tv
    - cozinha: luz, bancada
    - quarto_2: luz
    - circulacao: corredor, escada
    - garagem: tanque, escada, portao

    acao: ligar ou desligar.
    brilho: percentual de 1 a 100, somente quando suportado.
    cor: nome da cor em português, somente quando suportado.
    """
    comodo_chave, dispositivo_chave, item = obter_dispositivo(comodo, dispositivo)
    acao_normalizada = normalizar(acao)

    if acao_normalizada not in {"ligar", "desligar"}:
        raise ValueError("A ação deve ser 'ligar' ou 'desligar'.")

    entity_id = item["entity_id"]
    domain = item["domain"]

    if acao_normalizada == "desligar":
        service = "turn_off"
        payload = {"entity_id": entity_id}
    else:
        service = "turn_on"
        payload = {"entity_id": entity_id}

        if brilho is not None:
            if not item.get("permite_brilho"):
                raise ValueError(f"{item['nome']} não permite controle de brilho.")
            brilho = max(1, min(100, int(brilho)))
            payload["brightness_pct"] = brilho

        if cor:
            if not item.get("permite_cor"):
                raise ValueError(f"{item['nome']} não permite alteração de cor.")

            cor_normalizada = normalizar(cor)
            if cor_normalizada in BRANCOS:
                payload["color_temp_kelvin"] = BRANCOS[cor_normalizada]
            elif cor_normalizada in CORES:
                payload["rgb_color"] = CORES[cor_normalizada]
            else:
                cores_disponiveis = [
                    *CORES.keys(),
                    "branco",
                    "branco_frio",
                    "branco_neutro",
                    "branco_quente",
                ]
                raise ValueError(
                    f"Cor não reconhecida: {cor}. "
                    f"Cores disponíveis: {', '.join(cores_disponiveis)}"
                )

    await ha_request("POST", f"/api/services/{domain}/{service}", payload)

    return {
        "sucesso": True,
        "comodo": comodo_chave,
        "dispositivo": dispositivo_chave,
        "nome": item["nome"],
        "acao": acao_normalizada,
        "brilho": brilho,
        "cor": cor,
    }


@mcp.tool()
async def consultar_dispositivo(comodo: str, dispositivo: str) -> dict:
    """
    Consulta o estado atual de um dispositivo da casa.
    Use sempre que o usuário perguntar se algo está ligado ou desligado.
    """
    comodo_chave, dispositivo_chave, item = obter_dispositivo(comodo, dispositivo)
    resultado = await ha_request("GET", f"/api/states/{item['entity_id']}")

    estado = resultado.get("state")
    atributos = resultado.get("attributes", {})

    resposta = {
        "comodo": comodo_chave,
        "dispositivo": dispositivo_chave,
        "nome": item["nome"],
        "estado": estado,
        "ligado": estado == "on",
    }

    brightness = atributos.get("brightness")
    if brightness is not None:
        resposta["brilho_percentual"] = round((brightness / 255) * 100)

    if atributos.get("rgb_color") is not None:
        resposta["rgb_color"] = atributos["rgb_color"]

    if atributos.get("color_temp_kelvin") is not None:
        resposta["color_temp_kelvin"] = atributos["color_temp_kelvin"]

    if item.get("domain") == "media_player":
        resposta["ligado"] = estado != "off"
        resposta["fonte"] = atributos.get("source")
        resposta["aplicacao"] = atributos.get("app_name")
        if atributos.get("source_list") is not None:
            resposta["fontes_disponiveis"] = atributos.get("source_list")

    return resposta


def _listar_dispositivos_grupo(grupo: str):
    grupo_normalizado = normalizar(grupo)
    aliases_grupo = {
        "tudo": "casa",
        "todos": "casa",
        "casa_inteira": "casa",
        "todas_as_luzes": "luzes",
        "todas_luzes": "luzes",
        "luz": "luzes",
        "quarto2": "quarto_2",
    }
    grupo_normalizado = aliases_grupo.get(grupo_normalizado, grupo_normalizado)

    selecionados = []
    if grupo_normalizado == "casa":
        for comodo, dispositivos in DISPOSITIVOS.items():
            for chave, item in dispositivos.items():
                if item.get("desligar_global", False):
                    selecionados.append((comodo, chave, item))
    elif grupo_normalizado == "luzes":
        for comodo, dispositivos in DISPOSITIVOS.items():
            for chave, item in dispositivos.items():
                if item.get("categoria") == "luz":
                    selecionados.append((comodo, chave, item))
    elif grupo_normalizado in DISPOSITIVOS:
        for chave, item in DISPOSITIVOS[grupo_normalizado].items():
            selecionados.append((grupo_normalizado, chave, item))
    else:
        raise ValueError(
            "Grupo não reconhecido. "
            "Disponíveis: casa, luzes, quarto, sala, cozinha, "
            "quarto_2, circulacao e garagem."
        )

    return grupo_normalizado, selecionados


def _eh_excecao(comodo: str, chave: str, item: dict, excecoes_normalizadas: set[str]) -> bool:
    candidatos = {
        normalizar(chave),
        normalizar(item["nome"]),
        normalizar(f"{comodo}_{chave}"),
        *(normalizar(alias) for alias in item.get("aliases", [])),
    }
    return bool(candidatos & excecoes_normalizadas)


@mcp.tool()
async def controlar_grupo(
    grupo: str,
    acao: str,
    excecoes: list[str] | None = None,
) -> dict:
    """
    Controla vários dispositivos da casa de uma vez.

    Grupos: casa, luzes, quarto, sala, cozinha, quarto_2, circulacao e garagem.
    Ações: ligar ou desligar.
    Exceções podem ser informadas por nome lógico ou nome natural.
    """
    acao_normalizada = normalizar(acao)

    if acao_normalizada not in {"ligar", "desligar"}:
        raise ValueError("A ação deve ser 'ligar' ou 'desligar'.")

    grupo_normalizado, selecionados = _listar_dispositivos_grupo(grupo)

    if grupo_normalizado == "casa" and acao_normalizada == "ligar":
        raise ValueError(
            "Não é permitido ligar todos os dispositivos da casa de uma vez. "
            "Use um cômodo específico ou o grupo luzes."
        )

    excecoes_normalizadas = {
        normalizar(valor)
        for valor in (excecoes or [])
        if str(valor).strip()
    }

    if excecoes_normalizadas:
        selecionados = [
            (comodo, chave, item)
            for comodo, chave, item in selecionados
            if not _eh_excecao(comodo, chave, item, excecoes_normalizadas)
        ]

    if not selecionados:
        raise ValueError("Nenhum dispositivo restou para executar a ação.")

    entidades_por_dominio = {}
    for _comodo, _chave, item in selecionados:
        entidades_por_dominio.setdefault(item["domain"], []).append(item["entity_id"])

    service = "turn_on" if acao_normalizada == "ligar" else "turn_off"

    for domain, entity_ids in entidades_por_dominio.items():
        await ha_request(
            "POST",
            f"/api/services/{domain}/{service}",
            {"entity_id": entity_ids},
        )

    return {
        "sucesso": True,
        "grupo": grupo_normalizado,
        "acao": acao_normalizada,
        "quantidade": len(selecionados),
        "dispositivos": [
            {"comodo": comodo, "dispositivo": chave, "nome": item["nome"]}
            for comodo, chave, item in selecionados
        ],
        "excecoes": excecoes or [],
    }


def _resolver_opcao(valor: str, opcoes: list[str]) -> str:
    alvo = normalizar(valor)
    por_normalizado = {normalizar(opcao): opcao for opcao in opcoes}

    if alvo in por_normalizado:
        return por_normalizado[alvo]

    correspondencias = [
        opcao for opcao in opcoes if alvo in normalizar(opcao) or normalizar(opcao) in alvo
    ]

    if len(correspondencias) == 1:
        return correspondencias[0]

    if not correspondencias:
        raise ValueError(f"Opção não encontrada: {valor}. Disponíveis: {', '.join(opcoes)}")

    raise ValueError(
        f"Opção ambígua: {valor}. Correspondências: {', '.join(correspondencias)}"
    )


@mcp.tool()
async def controlar_tv(acao: str, destino: str | None = None) -> dict:
    """
    Controla a Roku TV da sala.

    Ações: ligar, desligar, abrir, home, volume_mais, volume_menos, mute,
    desmutar, play, pause e canal.
    """
    acao_normalizada = normalizar(acao)
    media_player = TV_ROKU["media_player"]

    aliases_acao = {
        "aumentar_volume": "volume_mais",
        "aumenta_volume": "volume_mais",
        "volume_up": "volume_mais",
        "diminuir_volume": "volume_menos",
        "abaixar_volume": "volume_menos",
        "abaixa_volume": "volume_menos",
        "volume_down": "volume_menos",
        "mudo": "mute",
        "silenciar": "mute",
        "tirar_mudo": "desmutar",
        "desmutar": "desmutar",
        "reproduzir": "play",
        "continuar": "play",
        "pausar": "pause",
        "inicio": "home",
        "tela_inicial": "home",
        "app": "abrir",
        "aplicativo": "abrir",
        "fonte": "abrir",
        "source": "abrir",
    }
    acao_normalizada = aliases_acao.get(acao_normalizada, acao_normalizada)

    if acao_normalizada == "ligar":
        await ha_request("POST", "/api/services/media_player/turn_on", {"entity_id": media_player})
    elif acao_normalizada == "desligar":
        await ha_request("POST", "/api/services/media_player/turn_off", {"entity_id": media_player})
    elif acao_normalizada == "home":
        await ha_request(
            "POST",
            "/api/services/media_player/select_source",
            {"entity_id": media_player, "source": "Home"},
        )
    elif acao_normalizada == "volume_mais":
        await ha_request("POST", "/api/services/media_player/volume_up", {"entity_id": media_player})
    elif acao_normalizada == "volume_menos":
        await ha_request("POST", "/api/services/media_player/volume_down", {"entity_id": media_player})
    elif acao_normalizada == "mute":
        await ha_request(
            "POST",
            "/api/services/media_player/volume_mute",
            {"entity_id": media_player, "is_volume_muted": True},
        )
    elif acao_normalizada == "desmutar":
        await ha_request(
            "POST",
            "/api/services/media_player/volume_mute",
            {"entity_id": media_player, "is_volume_muted": False},
        )
    elif acao_normalizada == "play":
        await ha_request("POST", "/api/services/media_player/media_play", {"entity_id": media_player})
    elif acao_normalizada == "pause":
        await ha_request("POST", "/api/services/media_player/media_pause", {"entity_id": media_player})
    elif acao_normalizada == "abrir":
        if not destino or not str(destino).strip():
            raise ValueError("Informe qual aplicativo ou fonte deseja abrir.")

        estado_tv = await ha_request("GET", f"/api/states/{media_player}")
        fontes = estado_tv.get("attributes", {}).get("source_list", [])

        if not fontes:
            raise ValueError("A TV não retornou a lista de aplicativos/fontes.")

        destino = _resolver_opcao(destino, fontes)
        await ha_request(
            "POST",
            "/api/services/media_player/select_source",
            {"entity_id": media_player, "source": destino},
        )
    elif acao_normalizada == "canal":
        if not destino or not str(destino).strip():
            raise ValueError("Informe qual canal deseja selecionar.")

        estado_canal = await ha_request("GET", f"/api/states/{TV_ROKU['canal']}")
        canais = estado_canal.get("attributes", {}).get("options", [])

        if not canais:
            raise ValueError("A TV não retornou a lista de canais.")

        destino = _resolver_opcao(destino, canais)
        await ha_request(
            "POST",
            "/api/services/select/select_option",
            {"entity_id": TV_ROKU["canal"], "option": destino},
        )
    else:
        raise ValueError(
            "Ação da TV não reconhecida. "
            "Disponíveis: ligar, desligar, abrir, home, volume_mais, "
            "volume_menos, mute, desmutar, play, pause e canal."
        )

    return {
        "sucesso": True,
        "dispositivo": "tv",
        "nome": "TV da sala",
        "acao": acao_normalizada,
        "destino": destino,
    }


@mcp.tool()
async def consultar_celular(tipo: str) -> dict:
    """
    Consulta informações do celular do usuário.

    Tipos: bateria, carregamento, wifi, conexao, armazenamento, localizacao e presenca.
    """
    tipo_normalizado = normalizar(tipo)
    aliases = {
        "battery": "bateria",
        "nivel_bateria": "bateria",
        "nivel_da_bateria": "bateria",
        "estado_bateria": "carregamento",
        "estado_da_bateria": "carregamento",
        "carregando": "carregamento",
        "ssid": "wifi",
        "wi_fi": "wifi",
        "rede_wifi": "wifi",
        "internet": "conexao",
        "connection": "conexao",
        "tipo_conexao": "conexao",
        "tipo_de_conexao": "conexao",
        "storage": "armazenamento",
        "espaco": "armazenamento",
        "espaco_livre": "armazenamento",
        "local": "localizacao",
        "onde_estou": "localizacao",
        "localizacao_atual": "localizacao",
        "casa": "presenca",
        "em_casa": "presenca",
    }
    tipo_normalizado = aliases.get(tipo_normalizado, tipo_normalizado)

    if tipo_normalizado not in SENSORES_CELULAR:
        raise ValueError(
            "Consulta de celular não reconhecida. "
            "Disponíveis: bateria, carregamento, wifi, conexao, "
            "armazenamento, localizacao e presenca."
        )

    sensor = SENSORES_CELULAR[tipo_normalizado]
    resultado = await ha_request("GET", f"/api/states/{sensor['entity_id']}")
    estado = resultado.get("state")
    atributos = resultado.get("attributes", {})

    resposta = {"tipo": tipo_normalizado, "nome": sensor["nome"], "estado": estado}

    if tipo_normalizado == "bateria":
        try:
            resposta["percentual"] = float(estado)
        except (TypeError, ValueError):
            resposta["percentual"] = None
    elif tipo_normalizado == "carregamento":
        estado_normalizado = normalizar(estado)
        resposta["carregando"] = estado_normalizado in {
            "charging",
            "full",
            "carregando",
            "completo",
        }
    elif tipo_normalizado == "wifi":
        resposta["wifi"] = estado
    elif tipo_normalizado == "conexao":
        resposta["conexao"] = estado
    elif tipo_normalizado == "armazenamento":
        resposta["valor"] = estado
        resposta["unidade"] = atributos.get("unit_of_measurement")
    elif tipo_normalizado == "presenca":
        resposta["em_casa"] = estado == "home"
    elif tipo_normalizado == "localizacao":
        resposta["localizacao"] = estado

    return resposta


@mcp.tool()
async def falar_alexa(mensagem: str) -> dict:
    """
    Faz a Alexa falar uma mensagem em voz alta.
    Use quando o usuário pedir explicitamente para falar, avisar, chamar ou dizer algo.
    """
    mensagem = str(mensagem).strip()

    if not mensagem:
        raise ValueError("A mensagem da Alexa não pode estar vazia.")

    await ha_request(
        "POST",
        "/api/services/notify/send_message",
        {"entity_id": ALEXA_NOTIFY_ENTITY, "message": mensagem},
    )

    return {"sucesso": True, "acao": "falar_alexa", "mensagem": mensagem}


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)
