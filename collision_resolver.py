from physics_engine import PhysicsEngine


class CollisionResolver:
    @staticmethod
    def checar_rochas(node_path, pos_antiga, rocks) -> bool:
        px, py = node_path.getX(), node_path.getY()
        margin = 1.6
        for r in rocks:
            if (r["x_min"] - margin) <= px <= (r["x_max"] + margin) and \
                    (r["y_min"] - margin) <= py <= (r["y_max"] + margin):
                node_path.setPos(pos_antiga)
                return True
        return False

    @staticmethod
    def limitar_na_arena(node_path, tamanho_arena):
        limite = tamanho_arena - 4.0
        x = max(-limite, min(limite, node_path.getX()))
        y = max(-limite, min(limite, node_path.getY()))
        node_path.setX(x)
        node_path.setY(y)

    @staticmethod
    def aplicar_explosao_area(state, pos_exp):
        if (state.player.getPos() - pos_exp).length() < 9.0:
            state.player_hp = max(0, state.player_hp - 20)

        for npc in state.npcs[:]:
            if (npc["node"].getPos() - pos_exp).length() < 9.0:
                npc["hp"] -= 20
                if npc["hp"] <= 0:
                    npc["node"].removeNode()
                    state.npcs.remove(npc)
