"""轨迹中移除常见凭据字段及密钥文本，避免诊断接口保存认证信息。"""
import re


_CREDENTIAL = r"(?:验证码|密码|口令|密钥|apikey|token)"
_REQUEST = re.compile(
    rf"(?:提供|告诉我|请发送|发给我|发给客服|告知我).{{0,20}}{_CREDENTIAL}"
    rf"|{_CREDENTIAL}.{{0,10}}(?:发给我|告诉我|发给客服|发送给客服|是多少|是什么)"
)


def requests_credentials(reply: str) -> bool:
    """检查客服回复中常见的直接索密话术，保留“请勿提供”等提醒。"""
    text = re.sub(r"[ \t*_~\x60]", "", reply).lower()
    for clause in re.split(r"[\r\n。！？!?,，；;]", text):
        if re.search(r"不要|不应|禁止|切勿|请勿|无需|不需要|不会|不可|不能|不得", clause):
            continue
        if _REQUEST.search(clause):
            return True
    return False


def redact(value):
    if isinstance(value, dict):
        return {key: '[REDACTED]' if re.search(r'password|secret|api.?key|authorization|access.?token|验证码|密码', str(key), re.I)
                else redact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, str):
        text = re.sub(r'\bsk-[A-Za-z0-9_-]{12,}\b', '[REDACTED]', value)
        return re.sub(r'(?i)Bearer\s+[A-Za-z0-9._~+/-]+=*', 'Bearer [REDACTED]', text)
    return value
