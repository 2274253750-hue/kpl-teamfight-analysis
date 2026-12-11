# kpl_lab.method_rating_adapter.py

from kpl_lab.method_schema import FORMAT as source
METHOD_BODY = source['json_schema']

def adapt_method_to_rating_format(method_body):
    """
    将 method schema body 包装成与 rating_schema 同形的响应格式，
    name 为 "method"，保持原枚举和证据字段原样，不生成任何评级。
    """
    return {
        "type": "json_schema",
        "json_schema": {
            "name": "method",
            "strict": True,
            "schema": method_body
        }
    }

# 导出适配后的格式，保持与 rating_schema 相同结构
FORMAT = adapt_method_to_rating_format(METHOD_BODY)
