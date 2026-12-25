import os
import re
import asyncio
import subprocess
import textwrap
import argparse
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

FFMPEG_CMD = imageio_ffmpeg.get_ffmpeg_exe()
TEMP_DIR = "temp_v4"
ASSETS_DIR = "../assets/img"
PARTICLES_VIDEO = "../assets/video/magical_particles_720p.mp4"
RESOLUTION = (1280, 720)
FPS = 25

STORY_CONFIG = {
    1: {
        "html_file": "../_site/cuentos/01-el-primer-movimiento.html",
        "output_video": "../assets/video/cuento_01_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "mundo_magico_1778904597376.png",
        "mapping": {
            "El puente era una columna": "puente_rio_central_1779239550750.png",
            "caballo que practicaba saltos": "caballo_l_equivocado_1779239565440.png",
            "sacrificó su alfil": "sacrificio_greco_1779239578282.png",
            "ACHÍS": "reina_estornudo_1779239591968.png"
        }
    },
    2: {
        "html_file": "../_site/cuentos/02-tic-tac-jaque-mate.html",
        "output_video": "../assets/video/cuento_02_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "tictac_reloj_1778905871501.png",
        "mapping": {
            "La noche antes del torneo": "martina_reloj_noche_1779250555984.png",
            "El gimnasio del colegio olía": "torneo_escolar_ajedrez_1779250574888.png",
            "El rival de la primera ronda se llamaba Tomás": "tomas_erizo_1778905884457.png",
            "En ese momento, Martina vio algo en la casilla e4": "peoncito_e4_1779250596021.png",
            "Y estrelló su alfil en a3": "mate_de_boden_1779250613804.png",
            "La señora que atendía llevaba un delantal": "kiosquera_torreta_1778905896331.png"
        }
    },
    3: {
        "html_file": "../_site/cuentos/03-la-clavada-del-alfil-exiliado.html",
        "output_video": "../assets/video/cuento_03_audiolibro.mp4",
        "default_voice": "es-US-AlonsoNeural",
        "default_image": "alfil_exiliado_1778944848314.png",
        "mapping": {}
    },
    4: {
        "html_file": "../_site/cuentos/04-el-caballo-salvaje.html",
        "output_video": "../assets/video/cuento_04_audiolibro.mp4",
        "default_voice": "es-MX-DaliaNeural",
        "default_image": "martina_vs_equis_1778968666455.png",
        "mapping": {
            "Martina jugó Cd5": "caballo_invencible_1778968679199.png",
            "Después de la partida": "martina_vs_equis_1778968666455.png"
        }
    },
    5: {
        "html_file": "../_site/cuentos/05-la-coronacion-de-peoncito.html",
        "output_video": "../assets/video/cuento_05_audiolibro.mp4",
        "default_voice": "es-MX-JorgeNeural",
        "default_image": "peoncito_octava_fila_1779034473779.png",
        "mapping": {}
    },
    6: {
        "html_file": "../_site/cuentos/06-la-jugada-invisible.html",
        "output_video": "../assets/video/cuento_06_audiolibro.mp4",
        "default_voice": "es-CO-SalomeNeural",
        "default_image": "martina_full_body_1778904544807.png",
        "mapping": {}
    },
    7: {
        "html_file": "../_site/cuentos/07-el-pescador-y-el-elegante.html",
        "output_video": "../assets/video/cuento_07_audiolibro.mp4",
        "default_voice": "es-AR-TomasNeural",
        "default_image": "mundo_magico_1778904597376.png",
        "mapping": {}
    },
    8: {
        "html_file": "../_site/cuentos/08-el-relampago-y-el-vikingo.html",
        "output_video": "../assets/video/cuento_08_audiolibro.mp4",
        "default_voice": "es-CL-CatalinaNeural",
        "default_image": "martina_full_body_1778904544807.png",
        "mapping": {}
    },
    9: {
        "html_file": "../_site/cuentos/09-la-sombra-que-jugaba.html",
        "output_video": "../assets/video/cuento_09_audiolibro.mp4",
        "default_voice": "es-PE-AlexNeural",
        "default_image": "mundo_magico_1778904597376.png",
        "mapping": {}
    },
    10: {
        "html_file": "../_site/cuentos/10-lo-que-no-se-ve-en-el-tablero.html",
        "output_video": "../assets/video/cuento_10_audiolibro.mp4",
        "default_voice": "es-VE-PaolaNeural",
        "default_image": "martina_full_body_1778904544807.png",
        "mapping": {}
    },
    11: {
        "html_file": "../_site/cuentos/11-la-ultima-grieta.html",
        "output_video": "../assets/video/cuento_11_audiolibro.mp4",
        "default_voice": "es-CO-GonzaloNeural",
        "default_image": "mundo_magico_1778904597376.png",
        "mapping": {}
    },
    12: {
        "html_file": "../_site/cuentos/12-el-peon-que-bailaba.html",
        "output_video": "../assets/video/cuento_12_audiolibro.mp4",
        "default_voice": "es-EC-AndreaNeural",
        "default_image": "martina_full_body_1778904544807.png",
        "mapping": {}
    },
    13: {
        "html_file": "../_site/cuentos/13-lo-que-estaba-escrito.html",
        "output_video": "../assets/video/cuento_13_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "martina_sombra_1779972341205.png",
        "mapping": {}
    },
    14: {
        "html_file": "../_site/cuentos/14-hielo-que-quema.html",
        "output_video": "../assets/video/cuento_14_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "martina_vs_leon_1780000000000.png",
        "mapping": {}
    },
    15: {
        "html_file": "../_site/cuentos/15-el-ultimo-capitulo.html",
        "output_video": "../assets/video/cuento_15_audiolibro.mp4",
        "default_voice": "es-MX-JorgeNeural",
        "default_image": "martina_sombra_split_1780000000000.png",
        "mapping": {}
    },
    16: {
        "html_file": "../_site/cuentos/16-fuego-contra-todos.html",
        "output_video": "../assets/video/cuento_16_audiolibro.mp4",
        "default_voice": "es-CO-SalomeNeural",
        "default_image": "martina_vs_leon_victory_1780000000000.png",
        "mapping": {}
    },
    17: {
        "html_file": "../_site/cuentos/17-el-pez-del-rio.html",
        "output_video": "../assets/video/cuento_17_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "martina_stokfi_fish_1780000000000.png",
        "mapping": {}
    },
    18: {
        "html_file": "../_site/cuentos/18-la-jugada-que-no-estaba.html",
        "output_video": "../assets/video/cuento_18_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "martina_vs_vera_engine_1780000000000.png",
        "mapping": {}
    },
    19: {
        "html_file": "../_site/cuentos/19-la-pieza-que-se-fue.html",
        "output_video": "../assets/video/cuento_19_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "cuento19_dama_reclutadora.png",
        "mapping": {
            "Martina jugó una partida": "cuento19_partida_honor.png"
        }
    },
    20: {
        "html_file": "../_site/cuentos/20-los-que-se-fueron.html",
        "output_video": "../assets/video/cuento_20_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "cuento20_club_vacio.png",
        "mapping": {
            "Esa noche, Martina se sentó": "cuento20_lista_caceria.png"
        }
    },
    21: {
        "html_file": "../_site/cuentos/21-la-caceria.html",
        "output_video": "../assets/video/cuento_21_audiolibro.mp4",
        "default_voice": "es-US-AlonsoNeural",
        "default_image": "cuento21_peoncito_entrenador.png",
        "mapping": {
            "A media mañana, llegó": "cuento21_primo_reconciliacion.png"
        }
    },
    22: {
        "html_file": "../_site/cuentos/22-cazadora-de-estrellas.html",
        "output_video": "../assets/video/cuento_22_audiolibro.mp4",
        "default_voice": "es-MX-DaliaNeural",
        "default_image": "cuento22_sacrificio_dama.png",
        "mapping": {
            "Después de la partida, Álvaro": "cuento22_regreso_alvaro.png"
        }
    },
    23: {
        "html_file": "../_site/cuentos/23-el-torneo-del-reino.html",
        "output_video": "../assets/video/cuento_23_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "cuento23_torneo_anuncio.png",
        "mapping": {}
    },
    24: {
        "html_file": "../_site/cuentos/24-cinco-minutos.html",
        "output_video": "../assets/video/cuento_24_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "cuento24_torneo_caos.png",
        "mapping": {}
    },
    25: {
        "html_file": "../_site/cuentos/25-la-coleccionista.html",
        "output_video": "../assets/video/cuento_25_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "cuento25_peoncito_olimpico.png",
        "mapping": {}
    },
    26: {
        "html_file": "../_site/cuentos/26-el-botin.html",
        "output_video": "../assets/video/cuento_26_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "cuento26_camas_medallas.png",
        "mapping": {}
    },
    27: {
        "html_file": "../_site/cuentos/27-la-medalla-esquiva.html",
        "output_video": "../assets/video/cuento_27_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "cuento27_sombra_atajo.png",
        "mapping": {}
    },
    28: {
        "html_file": "../_site/cuentos/28-el-segundo-lugar.html",
        "output_video": "../assets/video/cuento_28_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "cuento28_partida_final.png",
        "mapping": {}
    },
    29: {
        "html_file": "../_site/cuentos/29-demasiados-trofeos.html",
        "output_video": "../assets/video/cuento_29_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "cuento29_rey_bañera.png",
        "mapping": {}
    },
    30: {
        "html_file": "../_site/cuentos/30-el-problema-de-ganar.html",
        "output_video": "../assets/video/cuento_30_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "cuento30_podio_sobrecargado.png",
        "mapping": {}
    },
    31: {
        "html_file": "../_site/cuentos/31-el-gimnasio-del-tablero.html",
        "output_video": "../assets/video/cuento_31_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "cuento31_peoncito_box.png",
        "mapping": {}
    },
    32: {
        "html_file": "../_site/cuentos/32-el-puno-y-la-pieza.html",
        "output_video": "../assets/video/cuento_32_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "cuento32_gimnasio_hierro.png",
        "mapping": {}
    },
    33: {
        "html_file": "../_site/cuentos/33-entrenando-a-lo-loco.html",
        "output_video": "../assets/video/cuento_33_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "cuento33_entrenamiento_pies.png",
        "mapping": {}
    },
    34: {
        "html_file": "../_site/cuentos/34-la-escopeta-humana.html",
        "output_video": "../assets/video/cuento_34_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "cuento34_pelea_sendoro.png",
        "mapping": {}
    },
    35: {
        "html_file": "../_site/cuentos/35-el-puno-sucio.html",
        "output_video": "../assets/video/cuento_35_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "cuento35_reina_negra_consejo.png",
        "mapping": {}
    },
    36: {
        "html_file": "../_site/cuentos/36-la-pelea-final.html",
        "output_video": "../assets/video/cuento_36_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "cuento36_cara_a_cara.png",
        "mapping": {}
    },
    37: {
        "html_file": "../_site/cuentos/37-el-rey-que-paseaba-en-pantuflas.html",
        "output_video": "../assets/video/cuento_37_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "cuento37_martina_steinitz.png",
        "mapping": {}
    },
    38: {
        "html_file": "../_site/cuentos/38-el-filosofo-del-humo-y-los-dos-alfiles.html",
        "output_video": "../assets/video/cuento_38_audiolibro.mp4",
        "default_voice": "es-ES-AlvaroNeural",
        "default_image": "cuento38_martina_lasker.png",
        "mapping": {}
    },
    39: {
        "html_file": "../_site/cuentos/39-la-maquina-de-cristal-de-la-habana.html",
        "output_video": "../assets/video/cuento_39_audiolibro.mp4",
        "default_voice": "es-CU-BelkysNeural",
        "default_image": "cuento39_martina_capablanca.png",
        "mapping": {}
    },
    40: {
        "html_file": "../_site/cuentos/40-el-huracan-del-dragon-y-el-gato-siames.html",
        "output_video": "../assets/video/cuento_40_audiolibro.mp4",
        "default_voice": "es-CL-CatalinaNeural",
        "default_image": "cuento40_martina_alekhine.png",
        "mapping": {
            "Cxg4": "cuento40_dragon_alekhine.png",
            "sacrificio": "cuento40_dragon_alekhine.png",
            "clavada": "cuento40_dragon_alekhine.png"
        }
    },
    41: {
        "html_file": "../_site/cuentos/41-el-matematico-de-los-angulos-rectos.html",
        "output_video": "../assets/video/cuento_41_audiolibro.mp4",
        "default_voice": "es-MX-DaliaNeural",
        "default_image": "cuento41_martina_euwe.png",
        "mapping": {
            "Td7": "cuento41_torre_euwe.png",
            "séptima fila": "cuento41_torre_euwe.png",
            "Ch6+": "cuento41_torre_euwe.png",
            "Qxc5": "cuento41_torre_euwe.png"
        }
    },
    42: {
        "html_file": "../_site/cuentos/42-el-patriarca-de-acero-y-el-cuaderno-secreto.html",
        "output_video": "../assets/video/cuento_42_audiolibro.mp4",
        "default_voice": "es-CO-GonzaloNeural",
        "default_image": "cuento42_martina_botvinnik.png",
        "mapping": {
            "Txf7": "cuento42_rayo_botvinnik.png",
            "sacrificio": "cuento42_rayo_botvinnik.png",
            "rayo": "cuento42_rayo_botvinnik.png"
        }
    },
    43: {
        "html_file": "../_site/cuentos/43-el-baritono-de-la-gran-armonia.html",
        "output_video": "../assets/video/cuento_43_audiolibro.mp4",
        "default_voice": "es-ES-ElviraNeural",
        "default_image": "cuento43_martina_smyslov.png",
        "mapping": {
            "Dxe4": "cuento43_opera_smyslov.png",
            "Ab5+": "cuento43_opera_smyslov.png",
            "Bravissimo": "cuento43_opera_smyslov.png",
            "diapasón": "cuento43_opera_smyslov.png"
        }
    },
    44: {
        "html_file": "../_site/cuentos/44-el-mago-de-riga-y-el-bosque-de-dos-mas-dos-son-cinco.html",
        "output_video": "../assets/video/cuento_44_audiolibro.mp4",
        "default_voice": "es-MX-JorgeNeural",
        "default_image": "cuento44_martina_tal.png",
        "mapping": {
            "Cf4": "cuento44_bosque_sacrificio.png",
            "sacrificio": "cuento44_bosque_sacrificio.png",
            "chispas": "cuento44_bosque_sacrificio.png",
            "loco": "cuento44_bosque_sacrificio.png"
        }
    },
    45: {
        "html_file": "../_site/cuentos/45-la-muralla-de-granito-y-el-audifono-magico.html",
        "output_video": "../assets/video/cuento_45_audiolibro.mp4",
        "default_voice": "es-UY-MateoNeural",
        "default_image": "cuento45_martina_petrosian.png",
        "mapping": {
            "Te6": "cuento45_fortaleza_torre.png",
            "sacrificio": "cuento45_fortaleza_torre.png",
            "granito": "cuento45_fortaleza_torre.png",
            "muralla": "cuento45_fortaleza_torre.png"
        }
    },
    46: {
        "html_file": "../_site/cuentos/46-el-caballero-del-aire-y-el-gambito-inmortal.html",
        "output_video": "../assets/video/cuento_46_audiolibro.mp4",
        "default_voice": "es-AR-ElenaNeural",
        "default_image": "cuento46_martina_spassky.png",
        "mapping": {
            "Cxf7": "cuento46_gambito_rey.png",
            "sacrificio": "cuento46_gambito_rey.png",
            "Gambito": "cuento46_gambito_rey.png",
            "aplaudir": "cuento46_gambito_rey.png"
        }
    },
    47: {
        "html_file": "../_site/cuentos/47-el-nino-de-brooklyn-y-la-partida-del-siglo.html",
        "output_video": "../assets/video/cuento_47_audiolibro.mp4",
        "default_voice": "es-US-AlonsoNeural",
        "default_image": "cuento47_martina_fischer.png",
        "mapping": {
            "Ae6": "cuento47_sacrificio_del_siglo.png",
            "molinillo": "cuento47_sacrificio_del_siglo.png",
            "sacrificio": "cuento47_sacrificio_del_siglo.png",
            "DAMA": "cuento47_sacrificio_del_siglo.png"
        }
    },
    48: {
        "html_file": "../_site/cuentos/48-la-boa-de-hielo-y-el-coleccionista-de-estampillas.html",
        "output_video": "../assets/video/cuento_48_audiolibro.mp4",
        "default_voice": "es-US-PalomaNeural",
        "default_image": "cuento48_martina_karpov.png",
        "mapping": {
            "De4": "cuento48_boa_constrictora.png",
            "Axg6": "cuento48_boa_constrictora.png",
            "boa": "cuento48_boa_constrictora.png",
            "mate": "cuento48_boa_constrictora.png"
        }
    },
    49: {
        "html_file": "../_site/cuentos/49-el-ogro-de-baku-y-el-volcan-de-las-dos-torres.html",
        "output_video": "../assets/video/cuento_49_audiolibro.mp4",
        "default_voice": "es-PE-CamilaNeural",
        "default_image": "cuento49_martina_kasparov.png",
        "mapping": {
            "Txd4": "cuento49_inmortal_kasparov.png",
            "Te7": "cuento49_inmortal_kasparov.png",
            "volcán": "cuento49_inmortal_kasparov.png",
            "inmortal": "cuento49_inmortal_kasparov.png",
            "sacrificio": "cuento49_inmortal_kasparov.png",
            "Da7": "cuento49_inmortal_kasparov.png"
        }
    },
    50: {
        "html_file": "../_site/cuentos/50-el-muro-de-berlin-y-la-ciudad-sin-damas.html",
        "output_video": "../assets/video/cuento_50_audiolibro.mp4",
        "default_voice": "es-EC-AndreaNeural",
        "default_image": "cuento50_martina_kramnik.png",
        "mapping": {
            "muro": "cuento50_muro_berlin.png",
            "Muro": "cuento50_muro_berlin.png",
            "fortaleza": "cuento50_muro_berlin.png",
            "Berlín": "cuento50_muro_berlin.png",
            "piedra": "cuento50_muro_berlin.png",
            "castillo": "cuento50_muro_berlin.png"
        }
    },
    51: {
        "html_file": "../_site/cuentos/51-el-tigre-de-madras-y-el-rayo-de-los-veinte-segundos.html",
        "output_video": "../assets/video/cuento_51_audiolibro.mp4",
        "default_voice": "es-CR-MariaNeural",
        "default_image": "cuento51_martina_anand.png",
        "mapping": {
            "relámpago": "cuento51_relampago_madras.png",
            "rayo": "cuento51_relampago_madras.png",
            "Bc5": "cuento51_relampago_madras.png",
            "Ac5": "cuento51_relampago_madras.png",
            "Be3": "cuento51_relampago_madras.png",
            "Ae3": "cuento51_relampago_madras.png",
            "tigre": "cuento51_relampago_madras.png",
            "inmortal": "cuento51_relampago_madras.png",
            "Dxg2": "cuento51_relampago_madras.png"
        }
    },
    52: {
        "html_file": "../_site/cuentos/52-el-mozart-del-ajedrez-y-el-vikingo-de-los-finales.html",
        "output_video": "../assets/video/cuento_52_audiolibro.mp4",
        "default_voice": "es-UY-ValentinaNeural",
        "default_image": "cuento52_martina_carlsen.png",
        "mapping": {
            "sacrificio": "cuento52_sacrificio_dama_carlsen.png",
            "dama": "cuento52_sacrificio_dama_carlsen.png",
            "Dama": "cuento52_sacrificio_dama_carlsen.png",
            "Dh6": "cuento52_sacrificio_dama_carlsen.png",
            "Qh6": "cuento52_sacrificio_dama_carlsen.png",
            "mate": "cuento52_sacrificio_dama_carlsen.png",
            "corona": "cuento52_sacrificio_dama_carlsen.png"
        }
    },
    53: {
        "html_file": "../_site/cuentos/53-el-dragon-silencioso-y-el-salto-en-la-niebla.html",
        "output_video": "../assets/video/cuento_53_audiolibro.mp4",
        "default_voice": "es-PA-MargaritaNeural",
        "default_image": "cuento53_martina_ding.png",
        "mapping": {
            "clavada": "cuento53_autoclavada_astana.png",
            "autoclavada": "cuento53_autoclavada_astana.png",
            "Tg6": "cuento53_autoclavada_astana.png",
            "Rg6": "cuento53_autoclavada_astana.png",
            "dragón": "cuento53_autoclavada_astana.png",
            "inmortalidad": "cuento53_autoclavada_astana.png",
            "campeón": "cuento53_autoclavada_astana.png"
        }
    },
    54: {
        "html_file": "../_site/cuentos/54-el-nino-del-loto-y-la-corona-de-singapur.html",
        "output_video": "../assets/video/cuento_54_audiolibro.mp4",
        "default_voice": "es-VE-PaolaNeural",
        "default_image": "cuento54_martina_gukesh.png",
        "mapping": {
            "corona": "cuento54_corona_singapur.png",
            "loto": "cuento54_corona_singapur.png",
            "Singapur": "cuento54_corona_singapur.png",
            "campeón": "cuento54_corona_singapur.png",
            "Kh6": "cuento54_corona_singapur.png",
            "Bf7": "cuento54_corona_singapur.png",
            "lágrimas": "cuento54_corona_singapur.png",
            "historia": "cuento54_corona_singapur.png"
        }
    },
    55: {
        "html_file": "../_site/cuentos/55-martina-vs-sindarov-y-la-dama-de-cumpleanos.html",
        "output_video": "../assets/video/cuento_55_audiolibro.mp4",
        "default_voice": "es-UY-ValentinaNeural",
        "default_image": "cuento55_martina_sindarov.png",
        "mapping": {
            "De2": "cuento55_dama_cumpleanos.png",
            "dama": "cuento55_dama_cumpleanos.png",
            "Dama": "cuento55_dama_cumpleanos.png",
            "sacrificio": "cuento55_dama_cumpleanos.png",
            "cumpleaños": "cuento55_dama_cumpleanos.png",
            "corona": "cuento55_dama_cumpleanos.png",
            "campeón": "cuento55_dama_cumpleanos.png",
            "corona mundial": "cuento55_dama_cumpleanos.png"
        }
    }
}

os.makedirs(TEMP_DIR, exist_ok=True)


def create_transparent_text(text, filename):
    img = Image.new('RGBA', RESOLUTION, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    font_paths = [
        "arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
        "/usr/share/fonts/truetype/roboto/Roboto-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "arial.ttf"
    ]
    
    font = None
    for path in font_paths:
        try:
            font = ImageFont.truetype(path, 36)
            break
        except IOError:
            continue
            
    if font is None:
        font = ImageFont.load_default()
        
    lines = textwrap.wrap(text, width=50)
    line_height = 45
    total_height = len(lines) * line_height
    padding = 20
    y_start = RESOLUTION[1] - total_height - padding * 2 - 40
    
    draw.rectangle(
        [(RESOLUTION[0]*0.1, y_start), (RESOLUTION[0]*0.9, y_start + total_height + padding*2)],
        fill=(0, 0, 0, 200)
    )
    
    y_text = y_start + padding
    for line in lines:
        try:
            bbox = draw.textbbox((0, 0), line, font=font)
            width = bbox[2] - bbox[0]
        except:
            width = 600
        draw.text(
            ((RESOLUTION[0] - width) / 2, y_text),
            line,
            font=font,
            fill=(255, 255, 255, 255),
            stroke_width=2,
            stroke_fill=(0, 0, 0, 255)
        )
        y_text += line_height
        
    img.save(filename)

async def generate_tts(text, output_file, voice):
    import edge_tts
    import asyncio
    for attempt in range(3):
        try:
            communicate = edge_tts.Communicate(text, voice)
            await asyncio.wait_for(communicate.save(output_file), timeout=30.0)
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                return
        except Exception as e:
            print(f"Warning: TTS attempt {attempt+1} failed: {e}")
            if os.path.exists(output_file):
                try:
                    os.remove(output_file)
                except:
                    pass
        await asyncio.sleep(2.0)
    raise RuntimeError(f"Failed to generate TTS after 3 attempts for text: {text[:30]}...")

def render_clip(audio_file, bg_image, text_image, output_clip):
    filter_complex = (
        "[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
        "zoompan=z='min(zoom+0.001,1.5)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',"
        "scale=1280:720[bg_zoomed];"
        "[bg_zoomed][3:v]blend=all_mode='screen':all_opacity=0.8[with_particles];"
        "[with_particles][1:v]overlay=0:0:shortest=1[v]"
    )
    
    cmd = [
        FFMPEG_CMD, "-y", "-hide_banner", "-loglevel", "error",
        "-loop", "1", "-framerate", str(FPS), "-i", bg_image,
        "-loop", "1", "-framerate", str(FPS), "-i", text_image,
        "-i", audio_file,
        "-stream_loop", "-1", "-i", PARTICLES_VIDEO,
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "32", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest", output_clip
    ]
    subprocess.run(cmd, check=True)

async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--story", type=int, required=True, help="Number of the story to generate")
    parser.add_argument("--voice", type=str, help="TTS voice to use")
    args = parser.parse_args()

    if args.story not in STORY_CONFIG:
        print(f"Error: Config for story {args.story} not found.")
        return

    config = STORY_CONFIG[args.story]
    html_file = config["html_file"]
    output_video = config["output_video"]
    voice = args.voice if args.voice else config["default_voice"]
    mapping = config["mapping"]
    default_image = config["default_image"]

    os.makedirs(os.path.dirname(output_video), exist_ok=True)

    print(f"Analizando HTML de Cuento {args.story}...")
    with open(html_file, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
        
    article = soup.find("article", class_="story-body")
    timeline = []
    
    current_image = default_image
    
    for element in article.children:
        if element.name == "div" and "story-image-wrapper" in element.get("class", []):
            img_tag = element.find("img")
            if img_tag and img_tag.has_attr("src"):
                current_image = os.path.basename(img_tag["src"])
        elif element.name == "p":
            text = element.get_text(strip=True)
            if not text or "Fin del " in text or "Continuará" in text:
                continue
            
            for key_phrase, img_name in mapping.items():
                if key_phrase in text:
                    current_image = img_name
            
            timeline.append({"text": text, "image": current_image})
            
    clips_list = []
    print(f"Generando {len(timeline)} mini-clips con voz {voice}...")

    sem = asyncio.Semaphore(4)

    async def process_item(i, item):
        async with sem:
            text = item["text"]
            bg_name = item["image"]

            audio_file = os.path.join(TEMP_DIR, f"s{args.story}_audio_{i:03d}.mp3")
            text_img_file = os.path.join(TEMP_DIR, f"s{args.story}_text_{i:03d}.png")
            bg_file = os.path.join(ASSETS_DIR, bg_name)
            clip_file = os.path.join(TEMP_DIR, f"s{args.story}_clip_{i:03d}.mp4")

            if not os.path.exists(audio_file) or os.path.getsize(audio_file) == 0:
                await generate_tts(text, audio_file, voice)

            await asyncio.to_thread(create_transparent_text, text, text_img_file)

            if not os.path.exists(clip_file) or os.path.getsize(clip_file) == 0:
                await asyncio.to_thread(render_clip, audio_file, bg_file, text_img_file, clip_file)
                print(f"Renderizado clip {i+1}/{len(timeline)}", flush=True)
            return clip_file

    clips_list = await asyncio.gather(*(process_item(i, item) for i, item in enumerate(timeline)))

    print("Concatenando todo...")
    concat_txt = os.path.join(TEMP_DIR, f"s{args.story}_concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for clip in clips_list:
            abs_path = os.path.abspath(clip)
            safe_path = abs_path.replace('\\', '/')
            f.write(f"file '{safe_path}'\n")
            
    concat_cmd = [
        FFMPEG_CMD, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0",
        "-i", concat_txt,
        "-c", "copy",
        output_video
    ]
    subprocess.run(concat_cmd, check=True)
    print(f"¡Audiobook completado! Guardado en: {output_video}")

if __name__ == "__main__":
    asyncio.run(main())
