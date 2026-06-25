from panda3d.core import GeomVertexFormat, GeomVertexData, GeomVertexWriter, Geom, GeomTriangles, GeomNode, Vec4, Vec3
import math


class GeometryFactory:
    @staticmethod
    def criar_mesh_procedural(vertices, tri_indices, cor: Vec4):
        # Usamos o formato padrão completo posicão + normal + cor
        v_format = GeomVertexFormat.getV3n3c4()
        v_data = GeomVertexData('procedural', v_format, Geom.UHStatic)

        vertex_writer = GeomVertexWriter(v_data, 'vertex')
        normal_writer = GeomVertexWriter(v_data, 'normal')
        color_writer = GeomVertexWriter(v_data, 'color')

        for v in vertices:
            vertex_writer.addData3(v[0], v[1], v[2])
            normal_writer.addData3(v[3], v[4], v[5])
            color_writer.addData4(cor)

        tris = GeomTriangles(Geom.UHStatic)
        for i in range(0, len(tri_indices), 3):
            tris.addVertices(tri_indices[i], tri_indices[i + 1], tri_indices[i + 2])

        geom = Geom(v_data)
        geom.addPrimitive(tris)

        geom_node = GeomNode('mesh_node')
        geom_node.addGeom(geom)
        return geom_node

    @classmethod
    def criar_oceano(cls, tamanho_arena):
        t = tamanho_arena
        vertices = []
        indices = []
        subdivisoes = 60  # Alta densidade para o feixe da lanterna smoothly interceptar
        passo = (t * 2.0) / subdivisoes

        for i in range(subdivisoes + 1):
            y = -t + (i * passo)
            for j in range(subdivisoes + 1):
                x = -t + (j * passo)
                # Normal apontando estritamente para cima (0, 0, 1) para espalhar luz realista
                vertices.append((x, y, 0.0, 0.0, 0.0, 1.0))

        for i in range(subdivisoes):
            for j in range(subdivisoes):
                c1 = i * (subdivisoes + 1) + j
                c2 = c1 + 1
                c3 = (i + 1) * (subdivisoes + 1) + j
                c4 = c3 + 1
                indices.extend([c1, c2, c3, c2, c4, c3])

        return cls.criar_mesh_procedural(vertices, indices, Vec4(0.05, 0.22, 0.45, 1.0))

    @classmethod
    def criar_bloco_com_normais(cls, w, l, h, cor: Vec4):
        # Define 24 vértices (6 faces independentes) para que as normais não se misturem e causem borrões
        vertices = [
            # Frente (Normal: 0, -1, 0)
            (-w, -l, 0, 0, -1, 0), (w, -l, 0, 0, -1, 0), (w, -l, h, 0, -1, 0), (-w, -l, h, 0, -1, 0),
            # Trás (Normal: 0, 1, 0)
            (w, l, 0, 0, 1, 0), (-w, l, 0, 0, 1, 0), (-w, l, h, 0, 1, 0), (w, l, h, 0, 1, 0),
            # Esquerda (Normal: -1, 0, 0)
            (-w, l, 0, -1, 0, 0), (-w, -l, 0, -1, 0, 0), (-w, -l, h, -1, 0, 0), (-w, l, h, -1, 0, 0),
            # Direita (Normal: 1, 0, 0)
            (w, -l, 0, 1, 0, 0), (w, l, 0, 1, 0, 0), (w, l, h, 1, 0, 0), (w, -l, h, 1, 0, 0),
            # Topo (Normal: 0, 0, 1)
            (-w, -l, h, 0, 0, 1), (w, -l, h, 0, 0, 1), (w, l, h, 0, 0, 1), (-w, l, h, 0, 0, 1),
            # Base (Normal: 0, 0, -1)
            (-w, l, 0, 0, 0, -1), (w, l, 0, 0, 0, -1), (w, -l, 0, 0, 0, -1), (-w, -l, 0, 0, 0, -1)
        ]
        indices = []
        for i in range(0, 24, 4):
            indices.extend([i, i + 1, i + 2, i, i + 2, i + 3])
        return cls.criar_mesh_procedural(vertices, indices, cor)

    @classmethod
    def criar_rocha(cls, largura, comprimento, altura):
        return cls.criar_bloco_com_normais(largura / 2.0, comprimento / 2.0, altura, Vec4(0.32, 0.34, 0.36, 1.0))

    @classmethod
    def criar_barril(cls):
        # Primitiva hexagonal vertical para simular um barril de powerup de cura
        r = 1.0
        h = 1.8
        vertices = []
        lados = 8

        # Vértices da base e teto com normais radiais simuladas
        for i in range(lados):
            ang = (i / lados) * 3.14159 * 2.0
            cx = math.cos(ang)
            cy = math.sin(ang)
            # Base
            vertices.append((cx * r, cy * r, 0.0, cx, cy, 0.0))
            # Topo
            vertices.append((cx * r, cy * r, h, cx, cy, 0.0))

        indices = []
        for i in range(lados):
            b1 = i * 2
            t1 = b1 + 1
            b2 = ((i + 1) % lados) * 2
            t2 = b2 + 1
            indices.extend([b1, b2, t1, b2, t2, t1])

        return cls.criar_mesh_procedural(vertices, indices, Vec4(0.15, 0.65, 0.15, 1.0))  # Verde Powerup

    @classmethod
    def criar_navio(cls, cor: Vec4):
        # Navio com normais ajustadas manualmente por face
        v = [
            (0, 4, 1.5, 0, 0.7, 0.7),  # 0: Proa
            (-1.5, -3, 1.5, -0.7, -0.4, 0.5),  # 1: Popa Esq
            (1.5, -3, 1.5, 0.7, -0.4, 0.5),  # 2: Popa Dir
            (0, 3, 0, 0, 0.5, -0.8),  # 3: Quilha Frente
            (0, -3, 0, 0, -0.5, -0.8)  # 4: Quilha Trás
        ]
        indices = [0, 1, 2, 0, 3, 1, 0, 2, 3, 1, 3, 4, 2, 4, 3, 1, 4, 2]
        return cls.criar_mesh_procedural(v, indices, cor)

    @classmethod
    def criar_cubo(cls, tamanho, cor: Vec4):
        return cls.criar_bloco_com_normais(tamanho / 2.0, tamanho / 2.0, tamanho, cor)
