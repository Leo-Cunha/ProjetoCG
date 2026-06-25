from panda3d.core import load_prc_file_data
# Força a engine a carregar o plugin OpenAL e ativa o gerenciador de som nativo
#load_prc_file_data("", "audio-library-name p3openal_audio")
from direct.showbase.ShowBaseGlobal import globalClock
from sound_manager import SoundManager
from core_engine import CoreEngine
from input_manager import InputManager
from hud_manager import HUDManager
from game_state import GameState


class JogoBatalhaNaval(CoreEngine):
    def __init__(self):
        # Inicializa a janela, luzes e projeção 3D herdadas da CoreEngine
        super().__init__()

        # Estado do fluxo principal: "MENU", "JOGANDO", "FIM"
        self.estado_jogo = "MENU"
        self.nivel_atual = 1

        # Referências para limpeza fácil de nós 3D entre fases
        self.nos_fase = []

        # 1. Instancia o Gerenciador de Áudio. OBS: Sempre instanciar o som antes.
        self.sound = SoundManager(self)

        # 2. Instancia o Gerenciador de Entradas (Teclado e Câmera)
        self.inputs = InputManager(self)

        # 3. Instancia o Gerenciador de Interface 2D (Menus, Botões e Textos)
        self.hud = HUDManager(self)

        # 4. Instancia o Gerenciador da Lógica do Jogo (Física, Movimentação e IA)
        self.game_logic = GameState(self)

        # Abre o Menu Inicial com a seleção dos 6 níveis de dificuldade
        self.hud.exibir_menu_inicial()

    def iniciar_fase(self, nivel):
        """
        Orquestra a transição para uma nova partida ou nível.
        Chamado diretamente pelos botões do HUDManager.
        """
        self.nivel_atual = nivel
        self.estado_jogo = "JOGANDO"

        # Desliga a música do menu para iniciar os sons de batalha
        self.sound.tocar_musica_menu(ligar=False)

        # Limpa o cenário 3D e as interfaces anteriores
        self.game_logic.limpar_cenario()
        self.hud.limpar_interface()
        self.inputs.resetar_estados()

        # Inicializa as variáveis, o mapa, os inimigos, rochas e minas do nível
        self.game_logic.inicializar_nivel(nivel)

        # Ativa o laço de atualização do jogo (Game Loop) se não estiver ativo
        if not self.taskMgr.hasTaskNamed("MainGameLoop"):
            self.taskMgr.add(self.game_loop, "MainGameLoop")

    def game_loop(self, task):
        """
        6) O Laço Principal clássico da aplicação.
        Delega as etapas de atualização de estado, tratamento e renderização para as camadas.
        """
        # Se saiu do jogo para o menu ou tela de fim, interrompe a lógica mas mantém a tarefa
        if self.estado_jogo != "JOGANDO":
            return task.cont

        dt = globalClock.getDt()
        if dt > 0.1:
            return task.cont

        # Executa as atualizações lógicas e verifica se o jogo chegou ao fim
        jogo_continuando = self.game_logic.atualizar(dt)

        if not jogo_continuando:
            # O jogo acabou! Removemos a tarefa para liberar o ponteiro do mouse e a GUI 2D
            return task.done

        # Atualiza a projeção de câmera escolhida
        modo_camera = self.inputs.obter_camera_atual()
        if modo_camera == "3a_pessoa":
            self.atualizar_camera_terceira_pessoa(self.game_logic.player)
        elif modo_camera == "1a_pessoa":
            self.atualizar_camera_primeira_pessoa(self.game_logic.player)
        elif modo_camera == "isometrica":
            self.atualizar_camera_isometrica(self.game_logic.player)

        return task.cont


if __name__ == "__main__":
    # Instancia e roda o jogo
    jogo = JogoBatalhaNaval()
    jogo.run()
