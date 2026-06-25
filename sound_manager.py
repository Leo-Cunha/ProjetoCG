import os

# Correção de Case: Descobrimos o caminho absoluto real usando a API de Filename do Panda3D
from panda3d.core import Filename, ExecutionEnvironment

class SoundManager:
    def __init__(self, base_app):
        """
        Gerencia o carregamento e a execução de todos os efeitos sonoros do jogo.
        :param base_app: Instância principal do jogo (ShowBase).
        """
        self.app = base_app
        self.sons = {}
        self.carregar_efeitos()

    def carregar_efeitos(self):

        efeitos = {
            # Música do menu
            "intro": "intro.ogg",

            # Som de batida na pedra
            "hit_rock": "hit_rock.ogg",

            # Disparo de canhão
            "shot": "shot.ogg",

            # Explosão de mina marítima
            "mine_explosion": "mine_explosion.ogg",

            # Coleta de barril de cura
            "power_up": "power_up.ogg",

            # Navios afundando
            "npc_explosion": "npc_explosion.ogg",
            "player_explosion": "player_explosion.ogg",

            # Telas finais
            "win": "win.ogg",
            "game_over": "game_over.ogg"
        }

        # Descobre a pasta física /sons a partir do diretório onde o script está rodando
        diretorio_atual = Filename(ExecutionEnvironment.get_cwd()).to_os_specific()
        pasta_sons = os.path.join(diretorio_atual, "sons")
        print(pasta_sons)

        if not os.path.exists(pasta_sons):
            os.makedirs(pasta_sons)
            print(f"[ÁUDIO] Criada a pasta física em: {pasta_sons}")

        for nome, arquivo in efeitos.items():
            caminho_absoluto = os.path.join(pasta_sons, arquivo)

            if os.path.exists(caminho_absoluto):
                try:
                    # Converte o caminho do Windows para o formato de arquivo interno do Panda3D (Filename)
                    # Isso resolve o erro de argumento ausente do loadSound
                    panda_path = Filename.fromOsSpecific(caminho_absoluto)
                    panda_path.make_canonical()  # Força a correção de maiúsculas/minúsculas de acordo com o HD

                    # Carrega usando o método de fallback estático mais seguro da engine
                    som_carregado = self.app.loader.loadSfx(panda_path)

                    if som_carregado:
                        som_carregado.setVolume(1.0)
                        self.sons[nome] = som_carregado
                        print(f"✅ [ÁUDIO] Carregado com sucesso: {nome}")
                    else:
                        print(f"❌ [ÁUDIO] Arquivo corrompido ou formato WAV inválido: {nome}")
                        self.sons[nome] = None
                except Exception as e:
                    print(f"❌ [ÁUDIO] Erro de API ao ler {nome}: {e}")
                    self.sons[nome] = None
            else:
                print(f"⚠️ [ÁUDIO] Arquivo não encontrado na pasta sons/: {arquivo}")
                self.sons[nome] = None

        # Correção do AttributeError: Aplica o volume master no primeiro elemento ativo da lista de managers
        if self.app.sfxManagerList:
            self.app.sfxManagerList[0].setVolume(1.0)

    def tocar(self, nome_efeito):
        """Executa o som solicitado se ele estiver disponível na memória."""
        som = self.sons.get(nome_efeito)
        if som:
            som.play()
        else:
            print(f"[ÁUDIO - SIMULAÇÃO]: Tocando som de '{nome_efeito.upper()}'")

    def tocar_musica_menu(self, ligar=True):

        """Liga ou desliga a música do menu em modo de repetição contínua (loop)."""
        som = self.sons.get("intro")
        if som:
            if ligar:
                som.setLoop(True)
                som.play()
            else:
                som.stop()
        else:
            if ligar:
                print("[ÁUDIO - SIMULAÇÃO]: Tocando MÚSICA DO MENU em Loop")
            else:
                print("[ÁUDIO - SIMULAÇÃO]: Parando MÚSICA DO MENU")
