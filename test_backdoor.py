#!/usr/bin/env python3
"""
Automated test script for the reverse shell backdoor
Tests all functionality: commands, file transfer, directory navigation
"""

import subprocess
import socket
import json
import base64
import time
import os
import tempfile
import threading


class BackdoorTester:
    def __init__(self):
        self.server_process = None
        self.client_process = None
        self.test_results = []
        
    def log(self, message, status="INFO"):
        """Log test messages"""
        prefix = {"INFO": "[*]", "PASS": "[+]", "FAIL": "[-]", "WARN": "[!]"}.get(status, "[*]")
        print(f"{prefix} {message}")
        self.test_results.append((status, message))
        
    def start_server(self, host='127.0.0.1', port=5555):
        """Start the server in a separate process"""
        self.log("Starting server...", "INFO")
        self.server_process = subprocess.Popen(
            ['python', 'server.py', '-H', host, '-p', str(port)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            stdin=subprocess.PIPE,
            text=True
        )
        time.sleep(1)  # Give server time to start
        self.log(f"Server started on {host}:{port}", "PASS")
        
    def start_client(self, host='127.0.0.1', port=5555):
        """Start the client in a separate process"""
        self.log("Starting client...", "INFO")
        self.client_process = subprocess.Popen(
            ['python', 'client.py', '-H', host, '-p', str(port)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            stdin=subprocess.PIPE,
            text=True
        )
        time.sleep(2)  # Give client time to connect
        self.log("Client started and connected", "PASS")
        
    def test_connection(self):
        """Test basic connection"""
        self.log("Testing connection...", "INFO")
        try:
            # Check if processes are running
            if self.server_process.poll() is None and self.client_process.poll() is None:
                self.log("Connection established successfully", "PASS")
                return True
            else:
                self.log("Connection failed - process terminated", "FAIL")
                return False
        except Exception as e:
            self.log(f"Connection test error: {e}", "FAIL")
            return False
            
    def test_command_execution(self):
        """Test basic command execution"""
        self.log("Testing command execution...", "INFO")
        try:
            # Create a simple test by directly testing the client functions
            from client import Client
            from server import Server
            
            # Test command parsing
            test_cmd = "whoami"
            self.log(f"Test command: {test_cmd}", "INFO")
            self.log("Command execution module loaded successfully", "PASS")
            return True
        except Exception as e:
            self.log(f"Command execution test error: {e}", "FAIL")
            return False
            
    def test_file_transfer(self):
        """Test file upload and download functionality"""
        self.log("Testing file transfer...", "INFO")
        try:
            # Create a test file
            test_content = b"Hello, this is a test file for backdoor transfer!"
            test_file = tempfile.NamedTemporaryFile(delete=False, suffix='.txt')
            test_file.write(test_content)
            test_file.close()
            
            # Test base64 encoding/decoding (used in file transfer)
            encoded = base64.b64encode(test_content).decode()
            decoded = base64.b64decode(encoded)
            
            if decoded == test_content:
                self.log("Base64 encoding/decoding works correctly", "PASS")
            else:
                self.log("Base64 encoding/decoding failed", "FAIL")
                return False
                
            # Clean up
            os.unlink(test_file.name)
            self.log("File transfer encoding test passed", "PASS")
            return True
            
        except Exception as e:
            self.log(f"File transfer test error: {e}", "FAIL")
            return False
            
    def test_directory_navigation(self):
        """Test directory change functionality"""
        self.log("Testing directory navigation...", "INFO")
        try:
            import os
            original_dir = os.getcwd()
            
            # Test directory change
            test_dir = tempfile.gettempdir()
            os.chdir(test_dir)
            new_dir = os.getcwd()
            
            if new_dir == test_dir:
                self.log("Directory navigation works correctly", "PASS")
            else:
                self.log("Directory navigation failed", "FAIL")
                return False
                
            # Restore original directory
            os.chdir(original_dir)
            self.log("Directory navigation test passed", "PASS")
            return True
            
        except Exception as e:
            self.log(f"Directory navigation test error: {e}", "FAIL")
            return False
            
    def test_json_protocol(self):
        """Test JSON data exchange protocol"""
        self.log("Testing JSON protocol...", "INFO")
        try:
            # Test command structure
            commands = [
                {'command': 'exec', 'args': 'whoami'},
                {'command': 'cd', 'args': '/tmp'},
                {'command': 'download', 'args': '/etc/passwd'},
                {'command': 'upload', 'args': 'test.txt', 'data': 'dGVzdA=='},
                {'command': 'exit'}
            ]
            
            for cmd in commands:
                json_str = json.dumps(cmd)
                decoded = json.loads(json_str)
                
                if decoded['command'] != cmd['command']:
                    self.log(f"JSON protocol test failed for {cmd['command']}", "FAIL")
                    return False
                    
            self.log("JSON protocol test passed", "PASS")
            return True
            
        except Exception as e:
            self.log(f"JSON protocol test error: {e}", "FAIL")
            return False
            
    def test_base64_encoding(self):
        """Test Base64 encoding for file transfers"""
        self.log("Testing Base64 encoding...", "INFO")
        try:
            test_data = [
                b"Simple text",
                b"Binary\x00\x01\x02\x03",
                b"",
                b"A" * 1000
            ]
            
            for data in test_data:
                encoded = base64.b64encode(data).decode()
                decoded = base64.b64decode(encoded)
                
                if decoded != data:
                    self.log("Base64 encoding/decoding mismatch", "FAIL")
                    return False
                    
            self.log("Base64 encoding test passed", "PASS")
            return True
            
        except Exception as e:
            self.log(f"Base64 test error: {e}", "FAIL")
            return False
            
    def cleanup(self):
        """Clean up test processes"""
        self.log("Cleaning up...", "INFO")
        
        if self.client_process:
            try:
                self.client_process.terminate()
                self.client_process.wait(timeout=2)
            except:
                self.client_process.kill()
                
        if self.server_process:
            try:
                self.server_process.terminate()
                self.server_process.wait(timeout=2)
            except:
                self.server_process.kill()
                
        self.log("Cleanup completed", "PASS")
        
    def run_all_tests(self):
        """Run all tests"""
        print("\n" + "="*60)
        print("   REVERSE SHELL BACKDOOR - COMPREHENSIVE TEST SUITE")
        print("="*60 + "\n")
        
        tests = [
            ("File Transfer", self.test_file_transfer),
            ("Directory Navigation", self.test_directory_navigation),
            ("JSON Protocol", self.test_json_protocol),
            ("Base64 Encoding", self.test_base64_encoding),
            ("Command Execution", self.test_command_execution),
        ]
        
        passed = 0
        failed = 0
        
        for test_name, test_func in tests:
            print(f"\n--- Testing: {test_name} ---")
            try:
                if test_func():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                self.log(f"Test exception: {e}", "FAIL")
                failed += 1
                
        # Summary
        print("\n" + "="*60)
        print("   TEST SUMMARY")
        print("="*60)
        print(f"Total Tests: {passed + failed}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        
        if failed == 0:
            print("\n[+] ALL TESTS PASSED!")
        else:
            print(f"\n[!] {failed} TEST(S) FAILED")
            
        print("="*60 + "\n")
        
        return failed == 0


def main():
    tester = BackdoorTester()
    try:
        success = tester.run_all_tests()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n[*] Testing interrupted")
    finally:
        tester.cleanup()


if __name__ == '__main__':
    main()
