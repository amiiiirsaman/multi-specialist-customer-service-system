"""
Full 60 Conversation Test Runner
Starts server and runs the comprehensive test
"""
import subprocess
import sys
import time
import os
import asyncio
import aiohttp
import json
from datetime import datetime

BACKEND_DIR = r"d:\ai_Agentic_Multi-Specialist_Customer_Service_System\backend"
PORT = 8001
BASE_URL = f"http://localhost:{PORT}"
API = "/api/v1"


def start_server():
    """Start the server in a subprocess"""
    env = os.environ.copy()
    env["USE_SQLITE"] = "true"
    env["PYTHONIOENCODING"] = "utf-8"
    
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", 
         "--host", "0.0.0.0", "--port", str(PORT)],
        cwd=BACKEND_DIR,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    
    start = time.time()
    while time.time() - start < 60:
        line = process.stdout.readline()
        if "ready to serve" in line.lower() or "uvicorn running" in line.lower():
            time.sleep(3)
            return process
    return process


# Import test scenarios from the existing file
sys.path.insert(0, BACKEND_DIR)
from test_60_conversations import TEST_SCENARIOS


async def run_conversation(session, specialist, scenario, conv_num):
    """Run a single multi-turn conversation"""
    result = {
        "conv_num": conv_num,
        "specialist": specialist,
        "scenario": scenario["name"],
        "success": True,
        "turns": [],
        "total_time": 0
    }
    
    conv_start = time.time()
    
    # Create session
    try:
        async with session.post(
            f"{BASE_URL}{API}/sessions/start",
            json={"user_id": f"test_user_{conv_num}", "user_name": f"Test User {conv_num}", "channel": "web"}
        ) as response:
            if response.status != 200:
                result["success"] = False
                result["error"] = f"Session creation failed: {response.status}"
                return result
            data = await response.json()
            session_id = data["session_id"]
    except Exception as e:
        result["success"] = False
        result["error"] = f"Session creation error: {e}"
        return result
    
    # Run each turn
    for turn_num, message in enumerate(scenario["turns"], 1):
        turn_start = time.time()
        turn_result = {
            "turn": turn_num,
            "message": message[:50] + "..." if len(message) > 50 else message,
            "success": True
        }
        
        try:
            async with session.post(
                f"{BASE_URL}{API}/sessions/{session_id}/message",
                json={"text": message},
                timeout=aiohttp.ClientTimeout(total=120)
            ) as response:
                turn_result["duration"] = round(time.time() - turn_start, 1)
                
                if response.status != 200:
                    turn_result["success"] = False
                    turn_result["error"] = f"HTTP {response.status}"
                    result["success"] = False
                else:
                    data = await response.json()
                    turn_result["agent"] = data.get("agent_name", "Unknown")
                    turn_result["response_preview"] = data.get("content", "")[:80]
                    
        except asyncio.TimeoutError:
            turn_result["success"] = False
            turn_result["error"] = "Timeout"
            turn_result["duration"] = 120
            result["success"] = False
        except Exception as e:
            turn_result["success"] = False
            turn_result["error"] = str(e)
            result["success"] = False
        
        result["turns"].append(turn_result)
    
    result["total_time"] = round(time.time() - conv_start, 1)
    return result


async def run_all_tests():
    """Run all 60 conversations"""
    all_results = []
    conv_num = 0
    
    async with aiohttp.ClientSession() as session:
        # Health check
        try:
            async with session.get(f"{BASE_URL}/health") as response:
                if response.status != 200:
                    print(f"[FAIL] Backend not healthy: {response.status}")
                    return []
                print("[OK] Backend is healthy")
        except Exception as e:
            print(f"[FAIL] Cannot connect to backend: {e}")
            return []
        
        for specialist, scenarios in TEST_SCENARIOS.items():
            print(f"\n{'='*60}")
            print(f"SPECIALIST: {specialist.upper()} ({len(scenarios)} conversations)")
            print(f"{'='*60}")
            
            for scenario in scenarios:
                conv_num += 1
                print(f"\n[{conv_num:2d}/60] {scenario['name']}", end="", flush=True)
                
                result = await run_conversation(session, specialist, scenario, conv_num)
                all_results.append(result)
                
                if result["success"]:
                    avg_turn_time = result["total_time"] / len(scenario["turns"])
                    print(f" - PASS ({result['total_time']}s, {avg_turn_time:.1f}s/turn)")
                else:
                    print(f" - FAIL ({result.get('error', 'unknown error')})")
                
                # Small delay
                await asyncio.sleep(0.3)
    
    return all_results


def main():
    print("=" * 70)
    print("60 CONVERSATION COMPREHENSIVE TEST")
    print("=" * 70)
    
    print("\nStarting server...")
    server = start_server()
    time.sleep(3)
    
    try:
        results = asyncio.run(run_all_tests())
        
        if not results:
            print("\n[FAIL] No results - test could not run")
            return
        
        # Summary
        print("\n" + "=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)
        
        successful = sum(1 for r in results if r["success"])
        failed = len(results) - successful
        total_time = sum(r.get("total_time", 0) for r in results)
        
        print(f"Total conversations: {len(results)}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Success rate: {successful/len(results)*100:.1f}%")
        print(f"Total time: {total_time:.1f}s")
        print(f"Average per conversation: {total_time/len(results):.1f}s")
        
        # By specialist
        print("\nResults by specialist:")
        for specialist in TEST_SCENARIOS.keys():
            spec_results = [r for r in results if r["specialist"] == specialist]
            spec_success = sum(1 for r in spec_results if r["success"])
            spec_time = sum(r.get("total_time", 0) for r in spec_results)
            avg_time = spec_time / max(len(spec_results), 1)
            print(f"  {specialist}: {spec_success}/{len(spec_results)} passed, avg {avg_time:.1f}s/conv")
        
        # Show failures
        if failed > 0:
            print("\nFailed conversations:")
            for r in results:
                if not r["success"]:
                    print(f"  - [{r['conv_num']}] {r['specialist']}/{r['scenario']}")
                    for t in r["turns"]:
                        if not t.get("success"):
                            print(f"      Turn {t['turn']}: {t.get('error', '?')}")
        
        # Save results
        report_file = f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(os.path.join(BACKEND_DIR, report_file), "w") as f:
            json.dump(results, f, indent=2)
        print(f"\nDetailed results saved to: {report_file}")
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\nStopping server...")
        server.terminate()
        server.wait(timeout=5)
        print("Done!")


if __name__ == "__main__":
    main()
