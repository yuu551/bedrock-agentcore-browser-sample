"""
デプロイ済みのBrowserエージェントを呼び出すテストスクリプト
"""
import boto3
import json
from botocore.config import Config


def invoke_browser_agent():
    agent_arn = "arn:aws:bedrock-agentcore:us-west-2:YOUR_ACCOUNT_ID:runtime/browser_agent-XXXXXXXXXX"

    if "YOUR_ACCOUNT_ID" in agent_arn:
        print("エラー: agent_arnを実際の値に置き換えてください")
        return None
    
    config = Config(
        read_timeout=600,
        connect_timeout=300,
        retries={'max_attempts': 2}
    )

    client = boto3.client("bedrock-agentcore", region_name="us-west-2", config=config)

    queries = [
        "ラ・ムー と検索して特徴を教えてください",
    ]

    for i, query in enumerate(queries, 1):
        print(f"\n{'='*60}")
        print(f"テスト {i}: {query}")
        print(f"{'='*60}")

        payload = json.dumps({"prompt": query}).encode("utf-8")

        try:
            response = client.invoke_agent_runtime(
                agentRuntimeArn=agent_arn,
                qualifier="DEFAULT",
                payload=payload,
                contentType="application/json",
                accept="application/json",
            )

            if response.get("contentType") == "application/json":
                content = []
                for chunk in response.get("response", []):
                    content.append(chunk.decode("utf-8"))

                try:
                    result = json.loads("".join(content))
                    print("エージェント応答:")
                    print(result)
                except json.JSONDecodeError:
                    print("Raw応答:")
                    raw_content = "".join(content)
                    print(raw_content)
            else:
                print(f"予期しないContent-Type: {response.get('contentType')}")
                print(f"レスポンス: {response}")
        except Exception as e:
            print(f"エラー: {e}")
            if hasattr(e, "response"):
                error_message = e.response.get("Error", {}).get("Message", "No message")
                print(f"エラーメッセージ: {error_message}")


if __name__ == "__main__":
    invoke_browser_agent()