import unittest
import numpy as np
from piscina import Piscina
from danca import Danca
from transform import Transform
from types import SimpleNamespace
from time import perf_counter


class TestProjeto(unittest.TestCase):
    def test_gravidade(self):
        p = Piscina(10)
        p.anterior = p.pos.copy()
        y = p.pos[0, 1]
        p.passo()
        self.assertAlmostEqual(p.pos[0, 1], y - 9.81*p.h**2)

    def test_colisao(self):
        p = Piscina(10)
        p.pos[0] = [0, 5, 0]
        p.pos[1] = [.1, 5, 0]
        p.anterior = p.pos.copy()
        p.passo()
        self.assertAlmostEqual(np.linalg.norm(p.pos[0]-p.pos[1]), 2*p.raio)

    def test_limites(self):
        p = Piscina()
        p.agitar()
        for _ in range(180):
            p.passo()
        self.assertTrue(np.isfinite(p.pos).all())
        self.assertTrue((abs(p.pos[:, [0, 2]]) <= p.limite-p.raio+1e-9).all())
        self.assertTrue((p.pos[:, 1] >= p.raio).all())

    def test_danca(self):
        e = SimpleNamespace(**{f'trf_{n}': Transform() for n in
            ['all','base','haste1','haste2','haste3','cupula']})
        for nome, y in [('haste1',4),('haste2',17.15),('haste3',16.78),('cupula',18.12)]:
            getattr(e, 'trf_'+nome).translate(0,y,0)
        orig = {n: t.mat.copy() for n,t in vars(e).items()}
        d = Danca(e)
        for _ in range(2):
            d.iniciar()
            d.update(.9)
            self.assertAlmostEqual(e.trf_all.mat[1,3],22,places=4)
            self.assertAlmostEqual(e.trf_base.mat[0,0],-1,places=4)
            d.update(.9)
            for n,t in vars(e).items():
                np.testing.assert_allclose(t.mat,orig[n],atol=1e-5)


if __name__ == '__main__':
    unittest.main()
