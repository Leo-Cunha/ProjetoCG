from physics_engine import PhysicsEngine
from collision_resolver import CollisionResolver


class BulletPhysics:
    @staticmethod
    def atualizar_projeteis(state, dt):
        """Move as balas, limpa projéteis fora do mapa e calcula colisões."""
        balas_vivas = []

        for bullet in state.bullets:
            if bullet["node"].isEmpty():
                continue

            # Translação contínua baseada no vetor velocidade
            bullet["node"].setPos(bullet["node"].getPos() + bullet["vel"] * dt)
            pos_b = bullet["node"].getPos()

            # Colisão: Projétil atinge as Barreiras AABB das Rochas
            atingiu_pedra = False
            for r in state.rocks:
                if r["x_min"] <= pos_b.getX() <= r["x_max"] and r["y_min"] <= pos_b.getY() <= r["y_max"]:
                    bullet["node"].removeNode()
                    atingiu_pedra = True
                    break
            if atingiu_pedra:
                continue

            # Remove balas perdidas que viajam para fora da arena
            if pos_b.length() > (state.tamanho_arena_atual * 2.5):
                bullet["node"].removeNode()
                continue

            colidiu = False

            # Colisão: Bala do jogador contra navios inimigos
            if bullet["type"] == "player":
                for npc in state.npcs[:]:
                    if PhysicsEngine.checar_colisao_esferica(pos_b, bullet["radius"], npc["node"].getPos(), 2.0):
                        npc["hp"] -= 15
                        bullet["node"].removeNode()
                        colidiu = True
                        if npc["hp"] <= 0:
                            state.app.sound.tocar("npc_explosion")
                            npc["node"].removeNode()
                            state.npcs.remove(npc)
                        break
                if colidiu:
                    continue

            # Colisão: Bala de qualquer NPC contra o jogador
            if not colidiu and bullet["type"] == "npc":
                if PhysicsEngine.checar_colisao_esferica(pos_b, bullet["radius"], state.player.getPos(), 2.0):
                    state.player_hp = max(0, state.player_hp - 10)
                    bullet["node"].removeNode()
                    colidiu = True
                    if state.player_hp <= 0:
                        state.app.sound.tocar("player_explosion")
                        state.app.hud.exibir_tela_final("DERROTA")
                        return False  # Finaliza loop
                if colidiu:
                    continue

            # Colisão: Bala atinge uma mina marítima (Gera explosão em área)
            if not colidiu:
                for mine in state.mines[:]:
                    if PhysicsEngine.checar_colisao_esferica(
                            pos_b, bullet["radius"], mine["node"].getPos(), mine["radius"]
                    ):
                        CollisionResolver.aplicar_explosao_area(state, mine["node"].getPos())
                        mine["node"].removeNode()
                        state.app.sound.tocar("mine_explosion")
                        state.mines.remove(mine)
                        bullet["node"].removeNode()
                        colidiu = True
                        break
                if colidiu:
                    continue

            if not colidiu:
                balas_vivas.append(bullet)

        state.bullets = list(balas_vivas)
        return True
