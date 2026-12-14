"""用 Playwright 检查本机校园演示。默认模拟聊天响应，--live 额外发送真实问答。"""
import argparse
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import Page, expect, sync_playwright


def button(page: Page, name: str):
    return page.get_by_role("button", name=name, exact=True)


def check_layout(page: Page, width: int, output: Path):
    def navigate(label):
        if width <= 820:
            button(page, "切换导航").click()
        button(page, label).click()

    expect(page.locator(".connection-status")).to_have_text("服务在线")
    expect(page.locator(".category")).to_have_count(4)
    assert page.locator(".workspace").evaluate("(el) => el.scrollWidth <= el.clientWidth")
    page.screenshot(path=output / f"home-{width}.png")
    question = page.get_by_label("客户问题")
    for category in page.locator(".category").all():
        category.click()
        choices = page.locator("dialog[open] .question")
        expect(choices).to_have_count(3)
        text = choices.first.inner_text()
        choices.first.click()
        expect(question).to_have_value(text)
    questions = page.locator(".question-grid")
    before = questions.inner_text()
    button(page, "换一批").click()
    assert questions.inner_text() != before

    navigate("知识库")
    button(page, "发布闲置教材").click()
    expect(page.locator(".result-item").first).to_contain_text("ISBN", timeout=25000)
    page.screenshot(path=output / f"knowledge-{width}.png")
    navigate("评测中心")
    expect(button(page, "校园快测")).to_be_visible()
    navigate("服务大厅")

    attempts = []

    def simulate_chat(route):
        attempts.append(route.request.post_data_json)
        if len(attempts) == 1:
            route.fulfill(status=503, json={"detail": "暂时不可用"})
        else:
            route.fulfill(json={"conv_id": "ui-test", "response": "收到 **消息** <b>测试</b>"})

    page.route("**/api/python/chat", simulate_chat)
    question.fill("输入法选词")
    question.dispatch_event("keydown", {"key": "Enter", "isComposing": True})
    question.press("Shift+Enter")
    assert not attempts
    question.fill("测试重试")
    button(page, "发送").click()
    button(page, "重新发送").click()
    expect(page.locator(".answer strong")).to_have_text("消息")
    expect(page.locator(".answer b")).to_have_count(0)
    assert len(attempts) == 2
    assert attempts[0]["client_request_id"] == attempts[1]["client_request_id"]
    page.reload(wait_until="networkidle")
    expect(page.locator(".answer")).to_contain_text("测试")
    navigate("移除对话 测试重试")
    expect(page.locator(".history-list > div")).to_have_count(0)
    print(f"通过 {width}px 页面、资料检索、模拟错误重试和历史记录")


def check_live(page: Page, output: Path):
    # 隔离后端用户记忆，防止上一次的教材答案影响本次工具选择。
    button(page, "连接配置").click()
    page.get_by_label("用户 ID").fill(f"campus-test-{uuid4().hex[:10]}")
    button(page, "保存配置").click()

    def ask(text):
        page.get_by_label("客户问题").fill(text)
        with page.expect_response("**/api/python/chat", timeout=95000) as reply:
            button(page, "发送").click()
            expect(button(page, "发送")).to_be_disabled()
        assert reply.value.ok
        data = reply.value.json()
        print("处理结果", data["status"], data["agent_types"], data["tools_used"], data["latency_ms"], "ms")
        assert data["status"] == "success"
        expect(page.locator(".answer").last).to_have_text(data["response"].replace("**", ""))
        return data

    data = ask("请查知识库，校园二手平台发布闲置教材时，应填写哪些信息？请简短回答。")
    assert data["knowledge_used"] and "ISBN" in data["response"], data["response"]
    button(page, "协作详情").click()
    page.locator(".inspector-tools summary").click()
    expect(page.locator(".inspector-tools")).to_contain_text("search_knowledge_base")
    page.keyboard.press("Escape")
    button(page, "新建对话").click()
    data = ask("校园二手平台登录失败，报错 401，同时买教材重复扣款 38 元，怎么办？请简短回复。")
    assert {"technical", "billing"}.issubset(data["agent_types"])
    assert "38" in data["response"]
    followup = ask("请转人工客服。")
    assert followup["conv_id"] == data["conv_id"]
    assert followup["escalated"] and "38" in followup["response"] and "401" in followup["response"]
    page.screenshot(path=output / "handoff.png")
    print("通过本地模型问答、知识库工具调用、多客服协作与同会话人工交接")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=5173)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    output = Path("build/campus-ui")
    output.mkdir(parents=True, exist_ok=True)
    errors = []
    with sync_playwright() as runner:
        browser = runner.chromium.launch(args=["--disable-dev-shm-usage"])
        for width, height, live in [(1440, 920, False), (390, 844, False), (1440, 920, True)]:
            if live and not args.live:
                continue
            page = browser.new_page(viewport={"width": width, "height": height}, has_touch=width <= 820)
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(f"http://127.0.0.1:{args.port}/", wait_until="networkidle")
            if live:
                check_live(page, output)
            else:
                check_layout(page, width, output)
            page.close()
        browser.close()
    assert not errors, errors


if __name__ == "__main__":
    main()
