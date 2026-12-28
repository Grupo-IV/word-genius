"""Tema visual: cores, letras e medidas.

Todos os valores de cor, tamanho e espaço vêm daqui. Os ecrãs não repetem
cores nem medidas: pedem-nas a este módulo.
"""

# ---------------------------------------------------------------------------
# Cores (do guia e do protótipo)
# ---------------------------------------------------------------------------
FUNDO = (243, 236, 223)        # #F3ECDF
PRETO = (18, 18, 18)           # #121212
BRANCO = (255, 255, 255)       # #FFFFFF
CREME = (250, 247, 242)        # #FAF7F2

VERMELHO = (200, 16, 46)       # #C8102E  (Luanda, botão principal)
VERMELHO_ESCURO = (165, 13, 37)  # #A50D25
VERMELHO_TEXTO = (142, 11, 32)   # #8E0B20

DOURADO = (234, 179, 8)        # #EAB308  (Bengo)
DOURADO_ESCURO = (183, 134, 0)   # #B78600
DOURADO_TEXTO = (110, 80, 0)     # #6E5000

VERDE = (31, 107, 74)          # #1F6B4A  (Cuanza-Norte, certo)
VERDE_TEXTO = (26, 90, 62)       # #1A5A3E

AZUL = (35, 105, 122)          # #23697A  (Cuanza-Sul)

CINZA = (110, 100, 83)         # #6E6453
CINZA_CLARO = (138, 127, 108)    # #8A7F6C
CINZA_BORDA = (168, 156, 134)    # #A89C86

# Fundos suaves (cartões e etiquetas)
AMARELO_SUAVE = (252, 239, 196)  # #FCEFC4
ROSA_SUAVE = (251, 227, 228)     # #FBE3E4
VERDE_SUAVE = (220, 235, 226)    # #DCEBE2
BEGE = (233, 227, 215)           # #E9E3D7
BEGE_CLARO = (247, 241, 230)     # #F7F1E6
BEGE_LINHA = (238, 231, 218)     # #EEE7DA
BEGE_LINHA2 = (230, 223, 210)    # #E6DFD2
BEGE_BOTAO = (221, 211, 192)     # #DDD3C0 (botão inactivo)
BEGE_TEXTO = (90, 81, 66)        # #5A5142
MAPA_FUNDO = (247, 237, 216)     # #F7EDD8
GRELHA_OURO = (246, 220, 138)    # #F6DC8A

SOMBRA = (18, 18, 18)
MODAL_VEU = (18, 18, 18, 168)    # rgba(18,18,18,.66)

FOCO = (35, 105, 122)            # contorno de foco (#23697A)

# ---------------------------------------------------------------------------
# Regiões: cor de fundo, cor do traço (fg) e ícone
# ---------------------------------------------------------------------------
REGIOES = {
    "L": {"nome": "Luanda", "bg": VERMELHO, "fg": BRANCO, "icone": "ic_luanda"},
    "B": {"nome": "Bengo", "bg": DOURADO, "fg": PRETO, "icone": "ic_bengo"},
    "N": {"nome": "Cuanza-Norte", "bg": VERDE, "fg": BRANCO, "icone": "ic_norte"},
    "S": {"nome": "Cuanza-Sul", "bg": AZUL, "fg": BRANCO, "icone": "ic_sul"},
    "M": {"nome": "Malanje", "bg": PRETO, "fg": BRANCO, "icone": "ic_malanje"},
}

# ---------------------------------------------------------------------------
# Letras (ficheiros em recursos/letras)
# ---------------------------------------------------------------------------
FREDOKA_BOLD = "Fredoka-Bold.ttf"
FREDOKA_SEMI = "Fredoka-SemiBold.ttf"
FREDOKA_MEDIO = "Fredoka-Medium.ttf"
NUNITO = "Nunito-Medium.ttf"
NUNITO_BOLD = "Nunito-Bold.ttf"
NUNITO_XBOLD = "Nunito-ExtraBold.ttf"
