import math

from direct.showbase.ShowBaseGlobal import globalClock
from panda3d.core import Vec3, Vec4
from geometry_factory import GeometryFactory
from physics_engine import PhysicsEngine

# Importação das subcamadas organizacionais
from world_spawner import WorldSpawner
from collision_resolver import CollisionResolver
from enemy_ai import EnemyAI
from bullet_physics import BulletPhysics


class GameState:
    def __init__(self, base_app):
        self.app = base_app
        self.player = None
        self.player_hp = 100
        self.can_shoot = True
        self.shoot_cooldown = 0.0

        self.npcs = []
        self.bullets = []
        self.mines = []
        self.rocks = []
        self.barrels = []  # Correção do AttributeError: Nome unificado com o WorldSpawner

        self.tamanho_arena_atual = 100
        self.vel_npc_base = 5.0
        self.vida_npc_base = 100
        self.taxa_tiro_npc = 0.01

    def limpar_cenario(self):
        for no in self.app.nos_fase:
            if no and not no.isEmpty():
                no.removeNode()
        self.app.nos_fase.clear()
        self.npcs.clear()
        self.bullets.clear()
        self.mines.clear()
        self.rocks.clear()
        self.barrels.clear()

    def inicializar_nivel(self, nivel):
        # 1. Reset de atmosfera e neblina antes de aplicar as novas regras
        self.app.render.clear_fog()

        if nivel == 5:
            # --- FASE 5: NOITE COM LANTERNA E SOMBRAS ---
            self.app.render.set_shader_auto()  # Ativa Shaders para as sombras
            self.app.alight.setColor(Vec4(0.04, 0.04, 0.08, 1.0))  # Escuridão profunda
            self.app.render.set_light_off(self.app.dlnp)  # Apaga o Sol
        elif nivel == 6:
            # --- FASE 6: NEBLINA DENSA ---
            self.app.render.clear_shader()  # Remove sombras pesadas para focar no efeito volumétrico
            self.app.alight.setColor(Vec4(0.4, 0.4, 0.4, 1.0))  # Luz difusa cinzenta
            self.app.render.set_light(self.app.dlnp)  # Sol ativo para iluminar o nevoeiro
            self.configurar_neblina_densa()
        else:
            # --- FASES 1 A 4: DIA NORMAL ---
            self.app.render.clear_shader()
            self.app.alight.setColor(Vec4(0.4, 0.4, 0.4, 1.0))
            self.app.render.set_light(self.app.dlnp)

        # 2. Delega a construção do 3D procedural para o WorldSpawner
        WorldSpawner.spawn_tudo(self, nivel)
        self.app.hud.inicializar_hud_gameplay()

        # 3. Injeta a lanterna física acoplada à proa apenas na Fase 5
        if nivel == 5:
            from panda3d.core import Spotlight, PerspectiveLens

            lanterna = Spotlight('lanterna_navio')
            lanterna.setColor(Vec4(1.0, 1.0, 0.85, 1.0))  # Luz quente

            lente = PerspectiveLens()
            lente.setFov(45)
            lente.setNearFar(1, 90)
            lanterna.setLens(lente)

            lanterna.setShadowCaster(True, 1024, 1024)  # Ativa mapa de sombras dinâmicas

            self.lanterna_np = self.player.attachNewNode(lanterna)
            self.lanterna_np.setPos(0, 4.0, 1.6)
            self.lanterna_np.setHpr(0, -5, 0)

            self.app.render.set_light(self.lanterna_np)

    def configurar_neblina_densa(self):
        """Ativa e calibra o efeito volumétrico de neblina exponencial do Panda3D."""
        from panda3d.core import Fog

        # Cria um nevoeiro de coloração cinza-escura/bruma marítima
        nevoeiro = Fog("neblina_fase_6")
        nevoeiro.setColor(Vec4(0.25, 0.28, 0.32, 1.0))

        # Configura o decaimento exponencial (quanto maior o número, mais densa e perto a neblina fica)
        nevoeiro.setExpDensity(0.022)

        # Vincula o efeito diretamente na raiz do cenário 3D e na cor de fundo da janela
        self.app.render.set_fog(nevoeiro)
        self.app.setBackgroundColor(0.25, 0.28, 0.32)

    def disparar_projetil(self, emissor_np, tipo):
        node = GeometryFactory.criar_cubo(0.5, Vec4(1.0, 0.9, 0.0, 1.0))
        np = self.app.render.attachNewNode(node)
        self.app.nos_fase.append(np)

        self.app.sound.tocar("shot")

        rad = math.radians(emissor_np.getH())
        vel_x = -math.sin(rad) * 45.0
        vel_y = math.cos(rad) * 45.0

        np.setPos(emissor_np.getPos() + Vec3(vel_x * 0.1, vel_y * 0.1, 0.8))
        self.bullets.append({"node": np, "vel": Vec3(vel_x, vel_y, 0), "type": tipo, "radius": 0.5})

    def atualizar(self, dt):
        # Se estiver na última fase (Fase 6), deforma o mar para simular as ondas dinâmicas
        if hasattr(self.app, "nivel_atual") and self.app.nivel_atual == 6:
            self.atualizar_ondas_procedurais()

        # --- EFEITO VISUAL: MINAS PISCANTES ---
        tempo_global = globalClock.getFrameTime()
        # ... (restante do código original do método atualizar)

        # --- EFEITO VISUAL: MINAS PISCANTES ---
        tempo_global = globalClock.getFrameTime()
        fator_brilho = 0.7 + math.sin(tempo_global * 8.0) * 0.3
        for mine in self.mines:
            if not mine["node"].isEmpty():
                mine["node"].setColorScale(fator_brilho, fator_brilho, 0.0, 1.0)

        # Guarda cópia de posições para rollback em colisões com obstáculos
        pos_antiga_player = Vec3(self.player.getPos())
        pos_antigas_npcs = {npc["node"]: Vec3(npc["node"].getPos()) for npc in self.npcs}

        # --- MOVIMENTAÇÃO DO JOGADOR (PROPULSÃO) ---
        vel_linear = 22.0 if self.app.inputs.keys["shift"] else 12.0
        vel_rotacao = 38.0

        if self.app.inputs.keys["arrow_up"]: self.player.setY(self.player, vel_linear * dt)
        if self.app.inputs.keys["arrow_down"]: self.player.setY(self.player, -vel_linear * 0.5 * dt)
        if self.app.inputs.keys["arrow_left"]: self.player.setH(self.player, vel_rotacao * dt)
        if self.app.inputs.keys["arrow_right"]: self.player.setH(self.player, -vel_rotacao * dt)

        # Colisão: Jogador contra Rochas Indestrutíveis
        if CollisionResolver.checar_rochas(self.player, pos_antiga_player, self.rocks):
            self.player_hp = max(0, self.player_hp - 2)
            # Dispara o efeito sonoro de impacto com a pedra
            self.app.sound.tocar("hit_rock")
            if self.player_hp <= 0:
                self.app.sound.tocar("player_explosion")
                self.app.hud.exibir_tela_final("DERROTA")
                self.app.sound.tocar("game_over")
                return False

        CollisionResolver.limitar_na_arena(self.player, self.tamanho_arena_atual)

        # Recarga e Disparo do canhão principal
        if not self.can_shoot:
            self.shoot_cooldown -= dt
            if self.shoot_cooldown <= 0: self.can_shoot = True
        if self.app.inputs.keys["space"] and self.can_shoot:
            self.disparar_projetil(self.player, "player")
            self.can_shoot = False
            self.shoot_cooldown = 0.55

        # --- IA INIMIGA (Delegada para EnemyAI) ---
        EnemyAI.processar_npcs(self, dt)

        # Colisão secundária de rollback de NPCs contra as pedras
        for npc in self.npcs:
            if CollisionResolver.checar_rochas(npc["node"], pos_antigas_npcs[npc["node"]], self.rocks):
                npc["hp"] -= 2
            CollisionResolver.limitar_na_arena(npc["node"], self.tamanho_arena_atual)

        # --- FÍSICA DE PROJÉTEIS (Delegada para BulletPhysics) ---
        if not BulletPhysics.atualizar_projeteis(self, dt):
            return False

        # --- CONTATO DIRETO DE NAVIOS COM AS MINAS ---
        for mine in self.mines[:]:
            pos_m = mine["node"].getPos()
            if PhysicsEngine.checar_colisao_esferica(self.player.getPos(), 1.8, pos_m, mine["radius"]):
                self.player_hp = max(0, self.player_hp - 25)
                self.app.sound.tocar("mine_explosion")
                mine["node"].removeNode()
                self.mines.remove(mine)
                if self.player_hp <= 0:
                    self.app.hud.exibir_tela_final("DERROTA")
                    return False
                break

            for npc in self.npcs[:]:
                if PhysicsEngine.checar_colisao_esferica(npc["node"].getPos(), 1.8, pos_m, mine["radius"]):
                    npc["hp"] -= 25
                    mine["node"].removeNode()
                    self.mines.remove(mine)
                    if npc["hp"] <= 0:
                        npc["node"].removeNode()
                        self.npcs.remove(npc)
                    break

        # --- COLETÁVEIS: BARRIS DE POWERUP DE VIDA (Lista Corrigida) ---
        for b_up in self.barrels[:]:
            if PhysicsEngine.checar_colisao_esferica(self.player.getPos(), 1.8, b_up["node"].getPos(), 1.5):
                self.player_hp = min(100, self.player_hp + 30)  # Cura 30 pontos de HP
                self.app.sound.tocar("power_up")
                print(f"[COLETA] Barril de powerup coletado! Seu HP atual: {self.player_hp}")
                b_up["node"].removeNode()
                self.barrels.remove(b_up)
                break

        # Atualiza elementos 2D e valida fim de jogo por vitória
        self.app.hud.atualizar_hp_jogador(self.player_hp, len(self.npcs))

        if len(self.npcs) == 0:
            self.app.hud.exibir_tela_final("VITORIA")
            return False

        return True

    def atualizar_ondas_procedurais(self):
        """Modifica dinamicamente a altura Z dos vértices do mar para simular ondas na Fase 6."""
        if not hasattr(self, "oceano_np") or self.oceano_np.isEmpty():
            return

        from panda3d.core import GeomVertexReader, GeomVertexWriter

        # Acessa os dados internos da estrutura de vértices do mar
        geom_node = self.oceano_np.node()
        geom = geom_node.modify_geom(0)
        v_data = geom.modify_vertex_data()

        # Criamos leitores e escritores para modificar as coordenadas em tempo real
        v_reader = GeomVertexReader(v_data, 'vertex')
        v_writer = GeomVertexWriter(v_data, 'vertex')

        tempo = globalClock.getFrameTime()

        # Varre a grade de vértices aplicando a função de onda matemática
        while not v_reader.is_at_end():
            v = v_reader.get_data3()
            x, y, z = v[0], v[1], v[2]

            # Equação da onda: combina a distância radial com o tempo global
            # Altere o '0.6' para mudar a altura e o '4.0' para mudar a velocidade das ondas
            distancia = math.sqrt(x ** 2 + y ** 2)
            novo_z = math.sin(distancia * 0.15 - tempo * 4.0) * 0.6

            # Escreve a nova posição mantendo X e Y intactos
            v_writer.set_data3(x, y, novo_z)

