"""Testes da regra de permissão e da hierarquia de cargos (sem conectar ao Discord)."""

import unittest
from types import SimpleNamespace

import bot


DONO = bot.DONO_BOT_ID
DONO_SERVIDOR = 222
ADMIN = 333
MEMBRO = 444
BOT_ID = 999


class CargoFake:
    def __init__(self, position: int, cargo_id: int = 1):
        self.position = position
        self.id = cargo_id


def _usuario(user_id: int, cargo_topo: CargoFake | None = None, administrator: bool = False):
    dados = {
        "id": user_id,
        "guild_permissions": SimpleNamespace(administrator=administrator),
    }
    if cargo_topo is not None:
        dados["top_role"] = cargo_topo
    return SimpleNamespace(**dados)


def _membro(user_id: int, cargo_topo: CargoFake):
    return SimpleNamespace(id=user_id, top_role=cargo_topo)


def _guild(*, owner_id: int, bot_membro, membros=None):
    membros = membros or {}

    def get_member(user_id: int):
        return membros.get(user_id)

    return SimpleNamespace(owner_id=owner_id, me=bot_membro, get_member=get_member)


def _interacao(usuario, guild=None):
    return SimpleNamespace(user=usuario, guild=guild)


class TestPermissoes(unittest.TestCase):
    def test_dono_do_bot_passa_no_servidor_e_na_dm(self):
        guild = _guild(owner_id=DONO_SERVIDOR, bot_membro=_membro(BOT_ID, CargoFake(10)))
        self.assertTrue(bot.tem_permissao(_interacao(_usuario(DONO), guild)))
        self.assertTrue(bot.tem_permissao(_interacao(_usuario(DONO), None)))

    def test_dono_do_servidor_passa_no_proprio_servidor(self):
        guild = _guild(owner_id=DONO_SERVIDOR, bot_membro=_membro(BOT_ID, CargoFake(10)))
        self.assertTrue(bot.tem_permissao(_interacao(_usuario(DONO_SERVIDOR), guild)))

    def test_administrator_nao_basta(self):
        guild = _guild(owner_id=DONO_SERVIDOR, bot_membro=_membro(BOT_ID, CargoFake(10)))
        admin = _usuario(ADMIN, administrator=True)
        self.assertFalse(bot.tem_permissao(_interacao(admin, guild)))

    def test_membro_comum_e_recusado(self):
        guild = _guild(owner_id=DONO_SERVIDOR, bot_membro=_membro(BOT_ID, CargoFake(10)))
        self.assertFalse(bot.tem_permissao(_interacao(_usuario(MEMBRO), guild)))

    def test_dm_so_aceita_dono_do_bot(self):
        self.assertFalse(bot.tem_permissao(_interacao(_usuario(DONO_SERVIDOR), None)))
        self.assertFalse(bot.tem_permissao(_interacao(_usuario(ADMIN, administrator=True), None)))

    def test_dono_de_outro_servidor_nao_passa(self):
        guild = _guild(owner_id=DONO_SERVIDOR, bot_membro=_membro(BOT_ID, CargoFake(10)))
        self.assertFalse(bot.tem_permissao(_interacao(_usuario(555), guild)))

    def test_dm_config_so_dono_do_bot(self):
        guild = _guild(owner_id=DONO_SERVIDOR, bot_membro=_membro(BOT_ID, CargoFake(10)))
        self.assertTrue(bot.tem_permissao_dm_config(_interacao(_usuario(DONO), guild)))
        self.assertTrue(bot.tem_permissao_dm_config(_interacao(_usuario(DONO), None)))
        self.assertFalse(bot.tem_permissao_dm_config(_interacao(_usuario(DONO_SERVIDOR), guild)))
        self.assertFalse(
            bot.tem_permissao_dm_config(_interacao(_usuario(ADMIN, administrator=True), guild))
        )

    def test_comandos_existentes_permanecem(self):
        nomes = {cmd.name for cmd in bot.bot.tree.get_commands()}
        for esperado in (
            "banir",
            "expulsar",
            "silenciar",
            "criar_canal",
            "criar_categoria",
            "criar_cargo",
            "dar_cargo",
            "status",
            "dm",
            "dm_config",
        ):
            self.assertIn(esperado, nomes)


class TestHierarquia(unittest.TestCase):
    def setUp(self):
        self.cargo_bot = CargoFake(10, 10)
        self.cargo_alto = CargoFake(8, 8)
        self.cargo_medio = CargoFake(5, 5)
        self.cargo_baixo = CargoFake(2, 2)
        self.bot_membro = _membro(BOT_ID, self.cargo_bot)

    def _guild_padrao(self, invocador):
        return _guild(
            owner_id=DONO_SERVIDOR,
            bot_membro=self.bot_membro,
            membros={invocador.id: invocador},
        )

    def test_alvo_abaixo_do_bot_e_do_invocador_passa(self):
        invocador = _membro(DONO, self.cargo_alto)
        guild = self._guild_padrao(invocador)
        alvo = _membro(MEMBRO, self.cargo_baixo)
        self.assertIsNone(bot.verificar_hierarquia(_interacao(invocador, guild), alvo))

    def test_alvo_acima_ou_igual_ao_bot_falha(self):
        invocador = _membro(DONO, self.cargo_alto)
        guild = self._guild_padrao(invocador)
        alvo = _membro(MEMBRO, self.cargo_bot)
        erro = bot.verificar_hierarquia(_interacao(invocador, guild), alvo)
        self.assertIsNotNone(erro)
        self.assertIn("bot", erro.lower())

    def test_alvo_acima_do_invocador_falha_se_nao_for_dono_do_servidor(self):
        invocador = _membro(DONO, self.cargo_medio)
        guild = self._guild_padrao(invocador)
        alvo = _membro(MEMBRO, self.cargo_alto)
        erro = bot.verificar_hierarquia(_interacao(invocador, guild), alvo)
        self.assertIsNotNone(erro)
        self.assertIn("seu cargo", erro.lower())

    def test_dono_do_servidor_ignora_o_proprio_cargo_mas_nao_o_do_bot(self):
        invocador = _membro(DONO_SERVIDOR, self.cargo_baixo)
        guild = self._guild_padrao(invocador)
        alvo_ok = _membro(MEMBRO, self.cargo_alto)
        self.assertIsNone(bot.verificar_hierarquia(_interacao(invocador, guild), alvo_ok))

        alvo_alto_demais = _membro(MEMBRO, CargoFake(11, 11))
        erro = bot.verificar_hierarquia(_interacao(invocador, guild), alvo_alto_demais)
        self.assertIsNotNone(erro)
        self.assertIn("bot", erro.lower())

    def test_nao_modera_dono_do_servidor(self):
        invocador = _membro(DONO, self.cargo_alto)
        guild = self._guild_padrao(invocador)
        alvo = _membro(DONO_SERVIDOR, self.cargo_baixo)
        erro = bot.verificar_hierarquia(_interacao(invocador, guild), alvo)
        self.assertIsNotNone(erro)
        self.assertIn("dono do servidor", erro.lower())

    def test_dar_cargo_exige_cargo_abaixo_do_bot_e_do_invocador(self):
        invocador = _membro(DONO, self.cargo_medio)
        guild = self._guild_padrao(invocador)
        alvo = _membro(MEMBRO, self.cargo_baixo)

        self.assertIsNone(
            bot.verificar_hierarquia(
                _interacao(invocador, guild),
                alvo,
                self.cargo_baixo,
                proteger_dono_alvo=False,
            )
        )

        erro_bot = bot.verificar_hierarquia(
            _interacao(invocador, guild),
            alvo,
            self.cargo_bot,
            proteger_dono_alvo=False,
        )
        self.assertIsNotNone(erro_bot)
        self.assertIn("cargo informado", erro_bot.lower())

        erro_invocador = bot.verificar_hierarquia(
            _interacao(invocador, guild),
            alvo,
            self.cargo_alto,
            proteger_dono_alvo=False,
        )
        self.assertIsNotNone(erro_invocador)
        self.assertIn("conceder cargos", erro_invocador.lower())

    def test_dono_do_servidor_pode_receber_cargo_abaixo_do_bot(self):
        invocador = _membro(DONO, self.cargo_alto)
        guild = self._guild_padrao(invocador)
        alvo = _membro(DONO_SERVIDOR, CargoFake(20, 20))
        self.assertIsNone(
            bot.verificar_hierarquia(
                _interacao(invocador, guild),
                alvo,
                self.cargo_baixo,
                proteger_dono_alvo=False,
            )
        )

    def test_cargo_estritamente_abaixo_usa_posicao(self):
        self.assertTrue(bot.cargo_estritamente_abaixo(self.cargo_baixo, self.cargo_bot))
        self.assertFalse(bot.cargo_estritamente_abaixo(self.cargo_bot, self.cargo_bot))
        self.assertFalse(bot.cargo_estritamente_abaixo(self.cargo_alto, self.cargo_baixo))
        self.assertFalse(bot.cargo_estritamente_abaixo(None, self.cargo_bot))


if __name__ == "__main__":
    unittest.main()
