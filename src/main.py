import pygame
import cv2
import numpy as np

pygame.init()

# Definições da Janela
LARGURA_TELA = 800
ALTURA_TELA = 600
COR_FUNDO = (240, 248, 255) # Um azul alice bem suave e calmo
COR_TEXTO = (50, 50, 50)

tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
pygame.display.set_caption("Professor Digital")

fonte = pygame.font.SysFont("Arial", 24)

# --- Configuração da Câmera ---
cap = cv2.VideoCapture(0)

def desenhar_avatar(superficie):
    """
    Função temporária
    """
    centro_x = LARGURA_TELA // 4 * 3  
    centro_y = ALTURA_TELA // 2
    
    # Desenha o monitor (retângulo cinza)
    pygame.draw.rect(superficie, (100, 100, 100), (centro_x - 50, centro_y - 50, 100, 80))
    # Desenha a tela do monitor (retângulo azul claro)
    pygame.draw.rect(superficie, (200, 230, 255), (centro_x - 40, centro_y - 40, 80, 60))
    # Desenha os olhos (dois pontos pretos) - Expressão Neutra
    pygame.draw.circle(superficie, (0, 0, 0), (centro_x - 15, centro_y - 10), 3)
    pygame.draw.circle(superficie, (0, 0, 0), (centro_x + 15, centro_y - 10), 3)
    # Desenha um sorriso simples
    pygame.draw.arc(superficie, (0, 0, 0), (centro_x - 10, centro_y - 20, 20, 20), 3.14, 0, 2)

rodando = True
while rodando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

    # 2. Leitura da Câmera (OpenCV)
    sucesso, frame = cap.read()
    
    if sucesso:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = np.rot90(frame)     
        frame = pygame.surfarray.make_surface(frame) 
        
        frame = pygame.transform.scale(frame, (320, 240))
    
    tela.fill(COR_FUNDO) 
    
    if sucesso:
        tela.blit(frame, (50, 150))
        
    desenhar_avatar(tela)

    texto = fonte.render("Estou de olho em ti! Bons estudos.", True, COR_TEXTO)
    tela.blit(texto, (200, 50))

    #  o display
    pygame.display.update()

# --- Finalização ---
cap.release() # Libera a câmera
pygame.quit() # Fecha o Pygame