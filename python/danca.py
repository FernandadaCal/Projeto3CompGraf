import graphics_math as gm
from luxor.movement import Movement
from luxor.animation import Animation
from luxor.linearinterpolator import LinearInterpolator
from luxor.cubicinterpolator import CubicInterpolator


class Danca:
    def __init__(self, engine):
        self.engine = engine
        self.restante = 0.0
        # Cada pose guarda os angulos das tres hastes e da cupula.
        poses = [(0, 0, 0, 0), (-30, 120, -120, 30),
                 (10, 35, -35, 10), (-30, 120, -120, 30), (0, 0, 0, 0)]
        juntas = [engine.trf_haste1, engine.trf_haste2,
                  engine.trf_haste3, engine.trf_cupula]
        tempos = [0.4, 0.5, 0.5, 0.4]
        moves = []
        for i, tempo in enumerate(tempos):
            move = Movement(tempo)
            for j, junta in enumerate(juntas):
                move.add_rotation(junta, LinearInterpolator(
                    gm.vec3(poses[i][j], 0, 0), gm.vec3(poses[i+1][j], 0, 0)))
            if i in (1, 2):
                alturas = (0, 22) if i == 1 else (22, 0)
                tangentes = (44, 0) if i == 1 else (0, -44)
                move.add_translation(engine.trf_all, CubicInterpolator(
                    gm.vec3(0, alturas[0], 0), gm.vec3(0, tangentes[0], 0),
                    gm.vec3(0, alturas[1], 0), gm.vec3(0, tangentes[1], 0)))
                inicio = 0 if i == 1 else 180
                move.add_rotation(engine.trf_base, LinearInterpolator(
                    gm.vec3(0, inicio, 0), gm.vec3(0, inicio + 180, 0)))
            moves.append(move)
        self.animacao = Animation(moves)
        self.duracao = sum(tempos)

    def iniciar(self):
        if self.restante <= 0:
            self.restante = self.duracao

    def update(self, dt):
        if self.restante > 0:
            passo = min(dt, self.restante)
            self.animacao.advance(passo)
            self.restante -= passo
            if self.restante < 1e-8:
                # Elimina erros acumulados e garante a pose inicial.
                self.restante = 0
                self.animacao.curr = 0
                for move in self.animacao.moves:
                    move.t = 0
                e = self.engine
                for trf, altura in [(e.trf_all, 0), (e.trf_base, 0),
                    (e.trf_haste1, 4), (e.trf_haste2, 17.15),
                    (e.trf_haste3, 16.78), (e.trf_cupula, 18.12)]:
                    trf.load_identity()
                    trf.translate(0, altura, 0)
