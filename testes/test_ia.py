"""Testes da inteligência artificial: A*, CSP, regras do plural e previsão."""

import random
import unittest

from ia import astar, csp, previsao, regras
from jogo import angola, desafios
from jogo.partida import Historico, Mapa, carregar_mapa


class TestAEstrela(unittest.TestCase):
    def test_resultado_do_guia(self):
        caminho, custo, expandidas = astar.procurar(carregar_mapa())
        self.assertEqual(caminho, ["A", "C", "E", "G", "J", "K"])
        self.assertEqual((custo, expandidas), (7, 10))

    def test_peso_da_heuristica(self):
        mapa = carregar_mapa()
        custos = {peso: astar.procurar(mapa, peso=peso)[1:] for peso in (0, 1, 2)}
        self.assertEqual(custos, {0: (7, 11), 1: (7, 10), 2: (8, 6)})
        with self.assertRaises(ValueError):
            astar.procurar(mapa, peso=-1)

    def test_reage_a_outro_mapa(self):
        mapa = Mapa({"partida": "A", "chegada": "C", "paragens": {"A": 0, "B": 0, "C": 0},
                     "ligacoes": {"A": {"B": 1, "C": 5}, "B": {"C": 1}, "C": {}}})
        self.assertEqual(astar.procurar(mapa)[:2], (["A", "B", "C"], 2))
        mapa.ligacoes = {"A": {"B": 1}}
        self.assertEqual(astar.melhor_caminho(mapa), [])


class TestCruzadas(unittest.TestCase):
    def test_solucao_do_guia(self):
        self.assertEqual(csp.resolver(csp.POSICOES, desafios.GUIA),
                         {"H": "muxima", "V1": "kima", "V2": "kamba", "V3": "menya"})

    def test_sem_solucao(self):
        self.assertIsNone(csp.resolver(csp.POSICOES, ["muxima", "kima", "kamba"]))


class TestPlural(unittest.TestCase):
    def test_regras_dao_o_plural_do_dicionario(self):
        for palavra, dados in desafios.PALAVRAS.items():
            self.assertEqual(regras.plural(palavra, dados["tipo"])[0], dados["plural"])

    def test_encadeia_ate_ao_plural(self):
        factos, disparadas = regras.inferir(regras.factos_iniciais("mutu", "pessoa"))
        self.assertEqual([r.entao for r in disparadas],
                         [(("classe", "mu-/a-"),), (("tira", "mu"), ("põe", "a")),
                          (("tem", "plural"),)])
        self.assertIn(("tem", "plural"), factos)

    def test_a_ordem_das_regras_nao_muda_as_conclusoes(self):
        sorte = random.Random(3)
        for palavra, dados in desafios.PALAVRAS.items():
            iniciais = regras.factos_iniciais(palavra, dados["tipo"])
            esperado = regras.inferir(iniciais)[0]
            self.assertLessEqual(len([f for f in esperado if f[0] == "classe"]), 1)
            for _ in range(10):
                baralhadas = sorte.sample(regras.REGRAS, len(regras.REGRAS))
                self.assertEqual(regras.inferir(iniciais, baralhadas)[0], esperado)

    def test_sem_regra_nao_inventa_plural(self):
        self.assertEqual(regras.plural("kuenda", "verbo"), (regras.SEM_PLURAL, ""))
        self.assertEqual(regras.explicar("kuenda", "verbo")[1], [])

    def test_opcoes_tem_a_certa_e_nao_repetem(self):
        for palavra in desafios.candidatas("plural"):
            s = desafios.spec("H", palavra)
            self.assertIn(s["certa"], s["opcoes"])
            self.assertEqual(len(set(s["opcoes"])), 3)
            self.assertEqual(s["certa"], desafios.PALAVRAS[palavra]["plural"])


class TestPrevisao(unittest.TestCase):
    def test_formula_e_ajuste(self):
        h = Historico()
        self.assertEqual(previsao.probabilidades(h), [])
        self.assertEqual(previsao.probabilidade_erro(h, "mutu"), 0.5)
        h.registar_erro("mutu")
        h.registar_erro("mutu")
        h.registar_acerto("mutu")
        self.assertEqual(previsao.probabilidades(h), [{"palavra": "mutu", "valor": 60}])

    def test_desafio_escolhe_a_palavra_mais_dificil(self):
        h = Historico()
        self.assertEqual(desafios.escolher_palavra("B", h), "muxima")
        for p in desafios.PALAVRAS:
            h.registar_acerto(p)
        h.registar_erro("kamba")
        self.assertEqual(desafios.escolher_palavra("B", h), "kamba")
        self.assertNotEqual(desafios.escolher_palavra("B", h, ["kamba"]), "kamba")

    def test_niveis_trazem_palavras_novas(self):
        por_nivel = [set(desafios.candidatas("cartoes", n)) for n in (1, 2, 3)]
        self.assertTrue(por_nivel[0] < por_nivel[1] < por_nivel[2])
        self.assertTrue(set(desafios.GUIA) <= por_nivel[0])
        self.assertEqual(len({d["significado"] for d in desafios.PALAVRAS.values()}),
                         len(desafios.PALAVRAS))

    def test_cruzadas_mudam_e_tem_sempre_solucao(self):
        h = Historico()
        self.assertEqual(set(desafios.grelha_nova(h)["palavras"]),
                         {"muxima", "menya", "kima", "kamba"})
        for p in desafios.GUIA:
            h.registar_acerto(p)
        for nivel in (1, 2, 3):
            vistas = set()  # como a jogar: cada grelha acertada muda a seguinte
            for _ in range(20):
                g = desafios.grelha_nova(h, (), nivel)
                self.assertEqual(len(set(g["palavras"])), 4)
                self.assertTrue(set(g["palavras"]) <= set(desafios.candidatas("", nivel)))
                vistas.add(tuple(g["palavras"]))
                for p in g["palavras"]:
                    h.registar_acerto(p)
            self.assertGreater(len(vistas), 3)

    def test_todas_as_palavras_dao_desafios_validos(self):
        casos = [(no, p, n) for no in desafios.POR_NO for n in (1, 2, 3)
                 for p in desafios.candidatas(desafios.tipo(no), n)]
        for no, p, nivel in casos:
            with self.subTest(no=no, palavra=p, nivel=nivel):
                s = desafios.spec(no, p, nivel)
                if s["tipo"] == "cartoes":
                    self.assertEqual(len(set(s["opcoes"])), 4)
                if s["tipo"] == "forma":
                    self.assertEqual(sorted(s["soltas"]), sorted(s["alvo"]))
                    self.assertNotEqual("".join(s["soltas"]), s["alvo"])


class TestAngola(unittest.TestCase):
    def test_paragens_ficam_na_sua_provincia(self):
        mapa = carregar_mapa()
        for no in mapa.paragens:
            self.assertEqual(angola.provincia_em(*mapa.pos(no)),
                             angola.REGIAO_PROVINCIA[mapa.regiao(no)], no)

    def test_quiz(self):
        q = angola.OndeFica()
        self.assertEqual(len(set(q.perguntas)), 10)
        self.assertTrue(q.responder(q.alvo))
        self.assertIsNone(q.responder(q.alvo))  # já respondida
        q.seguinte()
        outras = [p for p in angola.PROVINCIAS if p != q.alvo]
        self.assertFalse(q.responder(outras[0]))
        self.assertIsNone(q.responder(outras[0]))
        self.assertFalse(q.respondida)
        self.assertFalse(q.responder(outras[1]))
        self.assertTrue(q.respondida)
        for _ in range(9):
            q.seguinte()
            q.responder(q.alvo)
        self.assertTrue(q.fim)
        self.assertEqual(q.pontos, 9)


if __name__ == "__main__":
    unittest.main()
