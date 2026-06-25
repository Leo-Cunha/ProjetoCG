import sys
from direct.gui.DirectGui import DirectButton, DirectLabel

class HUDManager:
    def __init__(self, base_app):
        """
        Gerencia todos os elementos 2D da interface de usuário (HUD e Menus).
        :param base_app: Instância principal do jogo (ShowBase).
        """
        self.app = base_app
        self.elementos_ui = []

        # Labels específicas para atualização em tempo real no loop
        self.lbl_player_hp = None
        self.lbl_nivel = None

    def limpar_interface(self):
        """Destrói e limpa todos os widgets 2D ativos na tela."""
        for elemento in self.elementos_ui:
            if elemento:
                elemento.destroy()
        self.elementos_ui.clear()
        self.lbl_player_hp = None
        self.lbl_nivel = None

    def exibir_menu_inicial(self):
        """Monta a tela inicial de seleção com os 6 níveis de dificuldade."""
        self.limpar_interface()

        # Dispara a música tema do menu inicial
        self.app.sound.tocar_musica_menu(ligar=True)

        # Posiciona a câmera do ShowBase para uma visualização estática bonita no menu
        self.app.camera.setPos(0, -40, 20)
        self.app.camera.lookAt(0, 0, 0)

        titulo = DirectLabel(
            text="BATALHA NAVAL 3D",
            scale=0.13,
            pos=(0, 0, 0.6),
            frameColor=(0, 0, 0, 0),
            text_fg=(1, 1, 1, 1)
        )
        subtitulo = DirectLabel(
            text="Selecione o Nível de Dificuldade:",
            scale=0.05,
            pos=(0, 0, 0.4),
            frameColor=(0, 0, 0, 0),
            text_fg=(0.9, 0.9, 0.9, 1)
        )
        self.elementos_ui.extend([titulo, subtitulo])

        # Distribui os botões verticais para os 6 níveis
        pos_y = 0.15
        for i in range(1, 7):
            btn = DirectButton(
                text=f"Nível {i}",
                scale=0.06,
                pos=(0, 0, pos_y),
                command=self.app.iniciar_fase,
                extraArgs=[i],
                frameSize=(-3, 3, -0.5, 0.9),
                frameColor=(0.15, 0.35, 0.65, 1),
                text_fg=(1, 1, 1, 1)
            )
            self.elementos_ui.append(btn)
            pos_y -= 0.15

    def inicializar_hud_gameplay(self):
        """Gera os elementos informativos textuais que ficam visíveis durante a batalha."""
        self.limpar_interface()

        # Texto do HP do jogador (Canto superior esquerdo)
        self.lbl_player_hp = DirectLabel(
            text="Seu Navio (HP): 100",
            scale=0.05,
            pos=(-1.1, 0, 0.9),
            frameColor=(0, 0, 0, 0.4),
            text_fg=(0.2, 0.8, 0.2, 1),
            text_align=0  # Alinhado à esquerda
        )

        # Texto com as informações da fase (Canto superior direito)
        self.lbl_nivel = DirectLabel(
            text=f"Fase: {self.app.nivel_atual} | Tecla 'C': Mudar Câmera",
            scale=0.04,
            pos=(0.4, 0, 0.9),
            frameColor=(0, 0, 0, 0.4),
            text_fg=(1, 1, 1, 1),
            text_align=0
        )

        self.elementos_ui.extend([self.lbl_player_hp, self.lbl_nivel])

    def atualizar_hp_jogador(self, hp_atual, inimigos_vivos):
        """Atualiza dinamicamente as strings de status na tela a cada quadro do jogo."""
        if self.lbl_player_hp:
            self.lbl_player_hp["text"] = f"Seu Navio (HP): {hp_atual} | Inimigos: {inimigos_vivos}"

            # Altera a cor do texto dependendo da gravidade do dano
            if hp_atual > 50:
                self.lbl_player_hp["text_fg"] = (0.2, 0.8, 0.2, 1)  # Verde
            elif hp_atual > 25:
                self.lbl_player_hp["text_fg"] = (0.9, 0.6, 0.0, 1)  # Laranja
            else:
                self.lbl_player_hp["text_fg"] = (0.9, 0.2, 0.2, 1)  # Vermelho

    def exibir_tela_final(self, resultado):
        """Gera a interface pós-jogo de acordo com o desfecho da partida."""
        self.limpar_interface()

        if resultado == "VITORIA":
            self.app.sound.tocar("win")
        else:
            self.app.sound.tocar("game_over")

        texto_resultado = "VITÓRIA!" if resultado == "VITORIA" else "GAME OVER!"
        cor_texto = (0.2, 0.9, 0.2, 1) if resultado == "VITORIA" else (0.9, 0.2, 0.2, 1)

        titulo = DirectLabel(
            text=texto_resultado,
            scale=0.14,
            pos=(0, 0, 0.4),
            frameColor=(0, 0, 0, 0),
            text_fg=cor_texto
        )
        self.elementos_ui.append(titulo)

        # Botão Reiniciar Fase atual
        btn_reiniciar = DirectButton(
            text="Reiniciar Partida",
            scale=0.06,
            pos=(0, 0, 0.08),
            command=self.app.iniciar_fase,
            extraArgs=[self.app.nivel_atual],
            frameColor=(0.25, 0.25, 0.25, 1),
            text_fg=(1, 1, 1, 1)
        )
        self.elementos_ui.append(btn_reiniciar)

        # Botão Próximo Nível (Apenas em caso de vitória e se não estiver no nível 6)
        if resultado == "VITORIA" and self.app.nivel_atual < 6:
            btn_proximo = DirectButton(
                text="Próximo Nível",
                scale=0.06,
                pos=(0, 0, -0.08),
                command=self.app.iniciar_fase,
                extraArgs=[self.app.nivel_atual + 1],
                frameColor=(0.15, 0.55, 0.15, 1),
                text_fg=(1, 1, 1, 1)
            )
            self.elementos_ui.append(btn_proximo)

        # Botão de retorno ao Menu Principal
        btn_menu = DirectButton(
            text="Voltar ao Menu",
            scale=0.06,
            pos=(0, 0, -0.24),
            command=self.exibir_menu_inicial,
            frameColor=(0.15, 0.4, 0.6, 1),
            text_fg=(1, 1, 1, 1)
        )
        self.elementos_ui.append(btn_menu)

        # Botão de saída imediata da aplicação (Exit)
        btn_sair = DirectButton(
            text="Encerrar Jogo",
            scale=0.06,
            pos=(0, 0, -0.4),
            command=sys.exit,
            frameColor=(0.55, 0.15, 0.15, 1),
            text_fg=(1, 1, 1, 1)
        )
        self.elementos_ui.append(btn_sair)
