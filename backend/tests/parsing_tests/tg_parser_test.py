from auto_admin_bot.tg_parser import TgParser
import pytest
import pytest_mock


@pytest.mark.asyncio
async def tg_parser_test(mocker: pytest_mock.MockerFixture):
    async_mock = mocker.AsyncMock(return_value="aaa")
    mocker.patch.object(TgParser, "_get_channel", new_callable=async_mock)
    print(await TgParser.get_new_posts("")) 