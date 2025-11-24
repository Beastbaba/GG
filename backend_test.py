#!/usr/bin/env python3
"""
RakshakAI Backend API Testing Suite
Tests all backend APIs according to priority order from test_result.md
"""

import asyncio
import aiohttp
import json
import os
import sys
from datetime import datetime
from typing import Dict, Any, List

# Get backend URL from frontend .env
BACKEND_URL = "https://security-sleuth.preview.emergentagent.com/api"

class RakshakAITester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.session_id = None
        self.test_results = []
        
    async def log_test(self, test_name: str, success: bool, details: str = "", response_data: Any = None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat(),
            "response_data": response_data
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {details}")
        if response_data and not success:
            print(f"   Response: {json.dumps(response_data, indent=2)}")
    
    async def make_request(self, method: str, endpoint: str, data: Dict = None) -> tuple:
        """Make HTTP request and return (success, response_data, status_code)"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            async with aiohttp.ClientSession() as session:
                if method.upper() == "GET":
                    async with session.get(url) as response:
                        response_data = await response.json()
                        return response.status < 400, response_data, response.status
                elif method.upper() == "POST":
                    headers = {"Content-Type": "application/json"}
                    async with session.post(url, json=data, headers=headers) as response:
                        response_data = await response.json()
                        return response.status < 400, response_data, response.status
        except Exception as e:
            return False, {"error": str(e)}, 500
    
    async def test_basic_connectivity(self):
        """Test basic API connectivity"""
        print("\n=== TESTING BASIC CONNECTIVITY ===")
        
        success, response, status = await self.make_request("GET", "/")
        await self.log_test(
            "Basic API Connectivity",
            success and status == 200,
            f"Status: {status}, Response: {response.get('message', 'No message')}" if success else f"Failed with status {status}",
            response
        )
        return success
    
    async def test_session_management(self):
        """Test session creation - HIGH PRIORITY"""
        print("\n=== TESTING SESSION MANAGEMENT (HIGH PRIORITY) ===")
        
        # Test new session creation
        success, response, status = await self.make_request("POST", "/chat/new-session")
        
        if success and "session_id" in response:
            self.session_id = response["session_id"]
            await self.log_test(
                "Session Creation",
                True,
                f"Created session: {self.session_id}",
                response
            )
            return True
        else:
            await self.log_test(
                "Session Creation",
                False,
                f"Failed to create session. Status: {status}",
                response
            )
            return False
    
    async def test_chat_investigation(self):
        """Test chat investigation API - HIGH PRIORITY"""
        print("\n=== TESTING CHAT INVESTIGATION API (HIGH PRIORITY) ===")
        
        if not self.session_id:
            await self.log_test(
                "Chat Investigation",
                False,
                "No session_id available for testing"
            )
            return False
        
        # Test different investigation types
        test_cases = [
            {
                "type": "general",
                "message": "Analyze the security posture of IP address 192.168.1.100",
                "expected_keywords": ["IP", "security", "analysis"]
            },
            {
                "type": "ip_scan", 
                "message": "Investigate IP 203.0.113.50 for potential threats",
                "expected_keywords": ["IP", "threat", "risk"]
            },
            {
                "type": "url_scan",
                "message": "Check if https://suspicious-site.com is malicious",
                "expected_keywords": ["URL", "domain", "malicious"]
            },
            {
                "type": "message_analysis",
                "message": "Analyze this suspicious email: 'Click here to verify your account immediately!'",
                "expected_keywords": ["phishing", "suspicious", "email"]
            }
        ]
        
        investigation_success = True
        
        for test_case in test_cases:
            data = {
                "message": test_case["message"],
                "session_id": self.session_id,
                "investigation_type": test_case["type"]
            }
            
            success, response, status = await self.make_request("POST", "/chat/investigate", data)
            
            if success:
                # Check if response has required fields
                has_content = "content" in response and response["content"]
                has_role = response.get("role") == "assistant"
                has_session = response.get("session_id") == self.session_id
                has_metadata = "metadata" in response and "risk_score" in response["metadata"]
                
                test_success = has_content and has_role and has_session and has_metadata
                
                details = f"Investigation type: {test_case['type']}"
                if test_success:
                    risk_score = response["metadata"].get("risk_score", "N/A")
                    details += f", Risk Score: {risk_score}, Response length: {len(response['content'])} chars"
                else:
                    missing = []
                    if not has_content: missing.append("content")
                    if not has_role: missing.append("role")
                    if not has_session: missing.append("session_id")
                    if not has_metadata: missing.append("metadata/risk_score")
                    details += f", Missing fields: {missing}"
                
                await self.log_test(
                    f"Chat Investigation - {test_case['type']}",
                    test_success,
                    details,
                    response if not test_success else None
                )
                
                if not test_success:
                    investigation_success = False
            else:
                await self.log_test(
                    f"Chat Investigation - {test_case['type']}",
                    False,
                    f"Request failed with status {status}",
                    response
                )
                investigation_success = False
        
        return investigation_success
    
    async def test_cerebras_ai_integration(self):
        """Test Cerebras AI integration quality - HIGH PRIORITY"""
        print("\n=== TESTING CEREBRAS AI INTEGRATION (HIGH PRIORITY) ===")
        
        if not self.session_id:
            await self.log_test(
                "Cerebras AI Integration",
                False,
                "No session_id available for testing"
            )
            return False
        
        # Test AI response quality with a specific cybersecurity query
        data = {
            "message": "What are the main indicators of a DDoS attack and how should I respond?",
            "session_id": self.session_id,
            "investigation_type": "general"
        }
        
        success, response, status = await self.make_request("POST", "/chat/investigate", data)
        
        if success and "content" in response:
            ai_response = response["content"]
            
            # Check for quality indicators
            quality_checks = {
                "has_content": len(ai_response) > 50,
                "mentions_ddos": "ddos" in ai_response.lower() or "denial of service" in ai_response.lower(),
                "provides_indicators": any(word in ai_response.lower() for word in ["indicator", "sign", "symptom", "traffic"]),
                "provides_response": any(word in ai_response.lower() for word in ["respond", "mitigation", "action", "block"]),
                "structured": any(char in ai_response for char in ["1.", "2.", "-", "*"]),
                "not_error": "error" not in ai_response.lower() and "apologize" not in ai_response.lower()
            }
            
            passed_checks = sum(quality_checks.values())
            total_checks = len(quality_checks)
            
            ai_quality_good = passed_checks >= (total_checks * 0.7)  # 70% of checks should pass
            
            details = f"Quality score: {passed_checks}/{total_checks}, Response length: {len(ai_response)} chars"
            if not ai_quality_good:
                failed_checks = [k for k, v in quality_checks.items() if not v]
                details += f", Failed checks: {failed_checks}"
            
            await self.log_test(
                "Cerebras AI Response Quality",
                ai_quality_good,
                details,
                {"response_preview": ai_response[:200] + "..." if len(ai_response) > 200 else ai_response} if not ai_quality_good else None
            )
            
            return ai_quality_good
        else:
            await self.log_test(
                "Cerebras AI Integration",
                False,
                f"Failed to get AI response. Status: {status}",
                response
            )
            return False
    
    async def test_chat_history(self):
        """Test chat history retrieval - MEDIUM PRIORITY"""
        print("\n=== TESTING CHAT HISTORY API (MEDIUM PRIORITY) ===")
        
        if not self.session_id:
            await self.log_test(
                "Chat History",
                False,
                "No session_id available for testing"
            )
            return False
        
        success, response, status = await self.make_request("GET", f"/chat/history/{self.session_id}")
        
        if success:
            has_session_id = response.get("session_id") == self.session_id
            has_messages = "messages" in response and isinstance(response["messages"], list)
            messages_count = len(response.get("messages", []))
            
            # Should have at least the messages from previous tests
            has_content = messages_count > 0
            
            test_success = has_session_id and has_messages and has_content
            
            details = f"Messages count: {messages_count}"
            if not test_success:
                missing = []
                if not has_session_id: missing.append("session_id")
                if not has_messages: missing.append("messages array")
                if not has_content: missing.append("message content")
                details += f", Issues: {missing}"
            
            await self.log_test(
                "Chat History Retrieval",
                test_success,
                details,
                response if not test_success else None
            )
            
            return test_success
        else:
            await self.log_test(
                "Chat History Retrieval",
                False,
                f"Request failed with status {status}",
                response
            )
            return False
    
    async def test_intelligence_apis(self):
        """Test IP and URL intelligence APIs - MEDIUM PRIORITY"""
        print("\n=== TESTING INTELLIGENCE APIs (MEDIUM PRIORITY) ===")
        
        if not self.session_id:
            await self.log_test(
                "Intelligence APIs",
                False,
                "No session_id available for testing"
            )
            return False
        
        intelligence_success = True
        
        # Test IP Intelligence
        ip_test_cases = [
            {"ip": "192.168.1.100", "expected_type": "private"},
            {"ip": "8.8.8.8", "expected_type": "public"},
            {"ip": "203.0.113.50", "expected_type": "public"}
        ]
        
        for test_case in ip_test_cases:
            data = {
                "ip_address": test_case["ip"],
                "session_id": self.session_id
            }
            
            success, response, status = await self.make_request("POST", "/intelligence/ip", data)
            
            if success:
                required_fields = ["ip", "type", "location", "risk_score", "reputation", "threats", "sources"]
                has_all_fields = all(field in response for field in required_fields)
                correct_ip = response.get("ip") == test_case["ip"]
                has_ai_analysis = "sources" in response and "ai_analysis" in response["sources"]
                
                test_success = has_all_fields and correct_ip and has_ai_analysis
                
                details = f"IP: {test_case['ip']}, Type: {response.get('type')}, Risk: {response.get('risk_score')}"
                if not test_success:
                    missing = [f for f in required_fields if f not in response]
                    details += f", Missing: {missing}" if missing else ""
                    if not has_ai_analysis:
                        details += ", No AI analysis"
                
                await self.log_test(
                    f"IP Intelligence - {test_case['ip']}",
                    test_success,
                    details,
                    response if not test_success else None
                )
                
                if not test_success:
                    intelligence_success = False
            else:
                await self.log_test(
                    f"IP Intelligence - {test_case['ip']}",
                    False,
                    f"Request failed with status {status}",
                    response
                )
                intelligence_success = False
        
        # Test URL Intelligence
        url_test_cases = [
            {"url": "https://google.com", "expected_safe": True},
            {"url": "https://phishing-example.com/login", "expected_safe": False},
            {"url": "http://suspicious-site.com", "expected_safe": False}
        ]
        
        for test_case in url_test_cases:
            data = {
                "url": test_case["url"],
                "session_id": self.session_id
            }
            
            success, response, status = await self.make_request("POST", "/intelligence/url", data)
            
            if success:
                required_fields = ["url", "domain", "risk_score", "reputation", "threats", "dns_records"]
                has_all_fields = all(field in response for field in required_fields)
                correct_url = response.get("url") == test_case["url"]
                has_ai_analysis = "dns_records" in response and "ai_analysis" in response["dns_records"]
                
                test_success = has_all_fields and correct_url and has_ai_analysis
                
                details = f"URL: {test_case['url']}, Risk: {response.get('risk_score')}, Reputation: {response.get('reputation')}"
                if not test_success:
                    missing = [f for f in required_fields if f not in response]
                    details += f", Missing: {missing}" if missing else ""
                    if not has_ai_analysis:
                        details += ", No AI analysis"
                
                await self.log_test(
                    f"URL Intelligence - {test_case['url']}",
                    test_success,
                    details,
                    response if not test_success else None
                )
                
                if not test_success:
                    intelligence_success = False
            else:
                await self.log_test(
                    f"URL Intelligence - {test_case['url']}",
                    False,
                    f"Request failed with status {status}",
                    response
                )
                intelligence_success = False
        
        return intelligence_success
    
    async def test_graph_and_reports(self):
        """Test Graph and Report APIs - LOW PRIORITY"""
        print("\n=== TESTING GRAPH & REPORTS APIs (LOW PRIORITY) ===")
        
        graph_reports_success = True
        
        # Test Graph API
        success, response, status = await self.make_request("GET", "/graph/mock-data")
        
        if success:
            has_nodes = "nodes" in response and isinstance(response["nodes"], list)
            has_relationships = "relationships" in response and isinstance(response["relationships"], list)
            nodes_count = len(response.get("nodes", []))
            relationships_count = len(response.get("relationships", []))
            
            test_success = has_nodes and has_relationships and nodes_count > 0 and relationships_count > 0
            
            details = f"Nodes: {nodes_count}, Relationships: {relationships_count}"
            
            await self.log_test(
                "Graph Mock Data",
                test_success,
                details,
                response if not test_success else None
            )
            
            if not test_success:
                graph_reports_success = False
        else:
            await self.log_test(
                "Graph Mock Data",
                False,
                f"Request failed with status {status}",
                response
            )
            graph_reports_success = False
        
        # Test Report Generation
        if self.session_id:
            data = {
                "session_id": self.session_id,
                "report_type": "summary"
            }
            
            success, response, status = await self.make_request("POST", "/reports/generate", data)
            
            if success:
                required_fields = ["report_id", "download_url", "created_at", "status"]
                has_all_fields = all(field in response for field in required_fields)
                
                details = f"Report ID: {response.get('report_id', 'N/A')}, Status: {response.get('status', 'N/A')}"
                
                await self.log_test(
                    "Report Generation",
                    has_all_fields,
                    details,
                    response if not has_all_fields else None
                )
                
                if not has_all_fields:
                    graph_reports_success = False
            else:
                await self.log_test(
                    "Report Generation",
                    False,
                    f"Request failed with status {status}",
                    response
                )
                graph_reports_success = False
        else:
            await self.log_test(
                "Report Generation",
                False,
                "No session_id available for testing"
            )
            graph_reports_success = False
        
        return graph_reports_success
    
    async def run_all_tests(self):
        """Run all tests in priority order"""
        print("🚀 Starting RakshakAI Backend API Tests")
        print(f"Backend URL: {self.base_url}")
        print("=" * 60)
        
        # Test basic connectivity first
        if not await self.test_basic_connectivity():
            print("\n❌ CRITICAL: Basic connectivity failed. Stopping tests.")
            return False
        
        # HIGH PRIORITY TESTS
        session_ok = await self.test_session_management()
        investigation_ok = await self.test_chat_investigation()
        ai_ok = await self.test_cerebras_ai_integration()
        history_ok = await self.test_chat_history()
        
        # MEDIUM PRIORITY TESTS
        intelligence_ok = await self.test_intelligence_apis()
        
        # LOW PRIORITY TESTS
        graph_reports_ok = await self.test_graph_and_reports()
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        # Critical issues
        critical_failures = []
        if not session_ok:
            critical_failures.append("Session Management")
        if not investigation_ok:
            critical_failures.append("Chat Investigation")
        if not ai_ok:
            critical_failures.append("Cerebras AI Integration")
        
        if critical_failures:
            print(f"\n❌ CRITICAL FAILURES: {', '.join(critical_failures)}")
            return False
        else:
            print(f"\n✅ All critical systems working!")
            return True

async def main():
    """Main test runner"""
    tester = RakshakAITester()
    success = await tester.run_all_tests()
    
    # Save detailed results
    with open("/app/backend_test_results.json", "w") as f:
        json.dump(tester.test_results, f, indent=2, default=str)
    
    print(f"\n📄 Detailed results saved to: /app/backend_test_results.json")
    
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)