import pygame
import cv2
import numpy as np
from cvzone.FaceMeshModule import FaceMeshDetector

# --- Configurações Iniciais ---
pygame.init()

LARGURA_TELA = 800
ALTURA_TELA = 600
COR_FUNDO = (240, 248, 255)
COR_TEXTO = (50, 50, 50)

tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
pygame.display.set_caption("Professor Digital - Módulo de Foco")
fonte = pygame.font.SysFont("Arial", 24)

# --- Configuração da Câmera e Detector de Malha ---
cap = cv2.VideoCapture(0)
# maxFaces=1: Focamos apenas no aluno principal para economizar processamento
detector = FaceMeshDetector(maxFaces=1)

def calcular_foco(rosto):
    """
    Calcula se o rosto está virado com base nos landmarks.
    Retorna: True (Focado) ou False (Distraído/Olhando para o lado)
    """
    # Pontos chave do MediaPipe FaceMesh:
    # 1: Ponta do nariz
    # 133: Canto do olho esquerdo (interno)
    # 362: Canto do olho direito (interno)
    # Usamos os cantos dos olhos para maior estabilidade que as orelhas
    
    ponto_nariz = rosto[1]
    olho_esq = rosto[133]
    olho_dir = rosto[362]

    # Distância Euclidiana (apenas eixo X é suficiente para rotação lateral simples)
    dist_esq = ponto_nariz[0] - olho_esq[0] # Distância Nariz -> Olho Esq
    dist_dir = olho_dir[0] - ponto_nariz[0] # Distância Olho Dir -> Nariz

    # Evita divisão por zero
    if dist_dir == 0: dist_dir = 0.01

    # Calcula a razão (Ratio)
    ratio = dist_esq / dist_dir

    # Calibragem:
    # Olhando reto: ratio fica próximo de 1.0 (ex: 0.8 a 1.2)
    # Olhando para esquerda: ratio diminui (< 0.5)
    # Olhando para direita: ratio aumenta (> 2.0)
    
    if 0.5 < ratio < 2.0:
        return True # Focado
    else:
        return False # Distraído

def desenhar_avatar(superficie, estado):
    centro_x = LARGURA_TELA // 4 * 3
    centro_y = ALTURA_TELA // 2
    
    # Cores baseadas no estado
    if estado == "focado":
        cor_monitor = (100, 100, 100) # Cinza
        cor_olhos = (0, 0, 0)
        cor_tela = (200, 230, 255) # Azul claro
    elif estado == "distraido":
        cor_monitor = (200, 150, 50) # Laranja (Alerta)
        cor_olhos = (50, 20, 0)
        cor_tela = (255, 230, 200)
    else: # ausente
        cor_monitor = (200, 80, 80) # Vermelho (Erro)
        cor_olhos = (50, 0, 0)
        cor_tela = (255, 200, 200)

    # Desenho Geométrico
    pygame.draw.rect(superficie, cor_monitor, (centro_x - 50, centro_y - 50, 100, 80))
    pygame.draw.rect(superficie, cor_tela, (centro_x - 40, centro_y - 40, 80, 60))
    
    # Olhos
    pygame.draw.circle(superficie, cor_olhos, (centro_x - 15, centro_y - 10), 3)
    pygame.draw.circle(superficie, cor_olhos, (centro_x + 15, centro_y - 10), 3)
    
    # Expressão (Boca)
    if estado == "focado":
        pygame.draw.arc(superficie, cor_olhos, (centro_x - 10, centro_y - 20, 20, 20), 3.14, 0, 2)
    elif estado == "distraido":
        # Boca reta de "atenção"
        pygame.draw.line(superficie, cor_olhos, (centro_x - 10, centro_y + 10), (centro_x + 10, centro_y + 10), 2)
    else: # ausente
        # Boca triste
        pygame.draw.arc(superficie, cor_olhos, (centro_x - 10, centro_y + 10, 20, 20), 0, 3.14, 2)

# --- Loop Principal ---
rodando = True
estado_atual = "ausente" # focado, distraido, ausente

while rodando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

    sucesso, frame = cap.read()
    
    if sucesso:
        # Detecta a malha facial
        # draw=False pois vamos desenhar nossa própria interface no Pygame
        frame, faces = detector.findFaceMesh(frame, draw=False)
        
        if faces:
            rosto = faces[0] # Pega o primeiro rosto detectado
            
            estou_focado = calcular_foco(rosto)
            
            if estou_focado:
                estado_atual = "focado"
                mensagem = "Ótimo foco! Continue assim."
            else:
                estado_atual = "distraido"
                mensagem = "Ei! Olhe para a tela."
        else:
            estado_atual = "ausente"
            mensagem = "Você saiu? Volte aqui!"

        # Preparação Visual
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_rotacionado = np.rot90(frame_rgb)
        frame_surface = pygame.surfarray.make_surface(frame_rotacionado)
        frame_surface = pygame.transform.scale(frame_surface, (320, 240))
    
    # --- Renderização ---
    tela.fill(COR_FUNDO)
    
    if sucesso:
        tela.blit(frame_surface, (50, 150))
        
    desenhar_avatar(tela, estado_atual)
    
    texto = fonte.render(mensagem, True, COR_TEXTO)
    tela.blit(texto, (200, 50))

    pygame.display.update()

cap.release()
pygame.quit()