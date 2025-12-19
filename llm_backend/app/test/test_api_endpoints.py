#!/usr/bin/env python3
"""测试API端点的独立脚本"""
import requests
import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

BASE_URL = "http://localhost:8000"

def test_chat_endpoint():
    """测试聊天接口"""
    print("\n=== 测试聊天接口 ===")
    
    test_data = {
        "user_id": "test_user_001",
        "messages": [
            {"role": "user", "content": "你好，这是一个测试问题"}
        ]
    }
    
    print(f"测试数据: {json.dumps(test_data, ensure_ascii=False)}")
    
    try:
        # 第一次请求 - 应该未命中缓存
        print("\n1. 第一次请求 (预期: 未命中缓存)")
        response = requests.post(f"{BASE_URL}/chat", json=test_data, stream=True)
        
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            print("响应内容:")
            full_response = ""
            for line in response.iter_lines():
                if line:
                    decoded_line = line.decode('utf-8')
                    if decoded_line.startswith('data: '):
                        content = json.loads(decoded_line[6:])
                        print(content, end='', flush=True)
                        full_response += content
            print()
            print(f"\n完整回复: {full_response}")
        else:
            print(f"错误: {response.text}")
            return False
        
        # 第二次请求 - 应该命中缓存
        print("\n2. 第二次请求 (预期: 命中缓存)")
        response = requests.post(f"{BASE_URL}/chat", json=test_data, stream=True)
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("响应内容:")
            full_response = ""
            for line in response.iter_lines():
                if line:
                    decoded_line = line.decode('utf-8')
                    if decoded_line.startswith('data: '):
                        content = json.loads(decoded_line[6:])
                        print(content, end='', flush=True)
                        full_response += content
            print()
            print(f"\n完整回复: {full_response}")
        else:
            print(f"错误: {response.text}")
            return False
        
        print("\n✅ 聊天接口测试通过")
        return True
        
    except Exception as e:
        print(f"\n❌ 聊天接口测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_reason_endpoint():
    """测试推理接口"""
    print("\n=== 测试推理接口 ===")
    
    test_data = {
        "user_id": "test_user_002",
        "messages": [
            {"role": "user", "content": "计算 2 + 2 的结果"}
        ]
    }
    
    print(f"测试数据: {json.dumps(test_data, ensure_ascii=False)}")
    
    try:
        # 第一次请求 - 应该未命中缓存
        print("\n1. 第一次请求 (预期: 未命中缓存)")
        response = requests.post(f"{BASE_URL}/reason", json=test_data, stream=True)
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("响应内容:")
            full_response = ""
            for line in response.iter_lines():
                if line:
                    decoded_line = line.decode('utf-8')
                    if decoded_line.startswith('data: '):
                        content = json.loads(decoded_line[6:])
                        print(content, end='', flush=True)
                        full_response += content
            print()
            print(f"\n完整回复: {full_response}")
        else:
            print(f"错误: {response.text}")
            return False
        
        # 第二次请求 - 应该命中缓存
        print("\n2. 第二次请求 (预期: 命中缓存)")
        response = requests.post(f"{BASE_URL}/reason", json=test_data, stream=True)
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("响应内容:")
            full_response = ""
            for line in response.iter_lines():
                if line:
                    decoded_line = line.decode('utf-8')
                    if decoded_line.startswith('data: '):
                        content = json.loads(decoded_line[6:])
                        print(content, end='', flush=True)
                        full_response += content
            print()
            print(f"\n完整回复: {full_response}")
        else:
            print(f"错误: {response.text}")
            return False
        
        print("\n✅ 推理接口测试通过")
        return True
        
    except Exception as e:
        print(f"\n❌ 推理接口测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=== API端点集成测试 ===")
    print(f"测试目标: {BASE_URL}")
    
    # 运行所有测试
    tests = [
        ("聊天接口", test_chat_endpoint),
        ("推理接口", test_reason_endpoint)
    ]
    
    all_passed = True
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"测试: {test_name}")
        print(f"{'='*50}")
        
        if not test_func():
            all_passed = False
    
    print(f"\n{'='*50}")
    print("测试完成总结:")
    print(f"{'='*50}")
    
    if all_passed:
        print("✅ 所有测试通过！")
        sys.exit(0)
    else:
        print("❌ 部分测试失败！")
        sys.exit(1)
