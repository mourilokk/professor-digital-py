import pygame
import cv2
import numpy as np
from cvzone.FaceDetectionModule import FaceDetector

# --- Configurações Iniciais ---
pygame.init()

LARGURA_TELA = 800
ALTURA_TELA = 600
COR_FUNDO = (240, 248, 255)
COR_TEXTO = (50, 50, 50)

tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
pygame.display.set_caption("Meu Parceiro de Estudos (Versão Inteligente)")
fonte = pygame.font.SysFont("Arial", 24)

# --- Configuração da Câmera ---
cap = cv2.VideoCapture(0)
# minDetectionCon=0.5: Significa que precisa de 50% de certeza para dizer que é um rosto
detector = FaceDetector(minDetectionCon=0.5)

def desenhar_avatar(superficie, estado_emocional):
    # Função Temporária
    centro_x = LARGURA_TELA // 4 * 3
    centro_y = ALTURA_TELA // 2
    
    if estado_emocional == "feliz":
        cor_monitor = (100, 100, 100)
        cor_olhos = (0, 0, 0)
    else: 
        cor_monitor = (200, 100, 100)
        cor_olhos = (50, 0, 0)

    # Monitor
    pygame.draw.rect(superficie, cor_monitor, (centro_x - 50, centro_y - 50, 100, 80))
    pygame.draw.rect(superficie, (200, 230, 255), (centro_x - 40, centro_y - 40, 80, 60))
    
    # Olhos e Boca
    pygame.draw.circle(superficie, cor_olhos, (centro_x - 15, centro_y - 10), 3)
    pygame.draw.circle(superficie, cor_olhos, (centro_x + 15, centro_y - 10), 3)
    
    if estado_emocional == "feliz":
        pygame.draw.arc(superficie, cor_olhos, (centro_x - 10, centro_y - 20, 20, 20), 3.14, 0, 2)
    else:
        pygame.draw.line(superficie, cor_olhos, (centro_x - 10, centro_y + 10), (centro_x + 10, centro_y + 10), 2)

rodando = True
usuario_presente = False

while rodando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

    sucesso, frame = cap.read()
    
    if sucesso:
        frame, bboxs = detector.findFaces(frame, draw=True)
        
        if bboxs:
            usuario_presente = True
        else:
            usuario_presente = False

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_rotacionado = np.rot90(frame_rgb)
        frame_surface = pygame.surfarray.make_surface(frame_rotacionado)
        frame_surface = pygame.transform.scale(frame_surface, (320, 240))
    
    tela.fill(COR_FUNDO)
    
    if sucesso:
        tela.blit(frame_surface, (50, 150))
        
    if usuario_presente:
        desenhar_avatar(tela, "feliz")
        mensagem = "Estou vendo você! Foco total."
    else:
        desenhar_avatar(tela, "preocupado")
        mensagem = "Ei? Volte para estudar!"

    texto = fonte.render(mensagem, True, COR_TEXTO)
    tela.blit(texto, (200, 50))

    pygame.display.update()

cap.release()
pygame.quit()