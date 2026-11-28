import numpy as np


class Piscina:
    def __init__(self, n=30):
        if not 10 <= n <= 50:
            raise ValueError('Use de 10 a 50 bolas')
        self.n = n
        self.raio = 0.23
        self.h = 1 / 120
        self.limite = 1.55
        self.iteracoes = 5
        self.reset()

    def reset(self):
        rng = np.random.default_rng(12)
        self.pos = np.array([
            [(i % 6 - 2.5) * 0.49, 0.8 + (i // 6) * 0.52,
             ((i // 6) % 3 - 1) * 0.5] for i in range(self.n)
        ], dtype=float)
        self.anterior = self.pos - rng.uniform(-0.012, 0.012, self.pos.shape)
        self.acumulado = 0.0

    def agitar(self):
        rng = np.random.default_rng()
        self.anterior -= rng.uniform(-0.015, 0.015, self.pos.shape)
        self.anterior[:, 1] -= 0.045

    def passo(self):
        # Verlet: a velocidade fica implicita nas duas posicoes.
        nova = self.pos + 0.995 * (self.pos - self.anterior)
        nova[:, 1] -= 9.81 * self.h ** 2
        self.anterior = self.pos.copy()
        self.pos = nova
        diametro = 2 * self.raio
        for _ in range(self.iteracoes):
            for i in range(self.n - 1):
                for j in range(i + 1, self.n):
                    delta = self.pos[j] - self.pos[i]
                    d2 = float(delta @ delta)
                    if d2 >= diametro ** 2:
                        continue
                    d = d2 ** 0.5
                    normal = delta / d if d > 1e-9 else np.array([1., 0., 0.])
                    correcao = normal * (diametro - d) / 2
                    self.pos[i] -= correcao
                    self.pos[j] += correcao
            for eixo in (0, 2):
                self.pos[:, eixo] = np.clip(self.pos[:, eixo],
                    -self.limite + self.raio, self.limite - self.raio)
            self.pos[:, 1] = np.maximum(self.pos[:, 1], self.raio)

    def update(self, dt):
        self.acumulado += min(max(dt, 0), 0.05)
        while self.acumulado >= self.h:
            self.passo()
            self.acumulado -= self.h
