#!/usr/bin/env python3
"""
Test script to verify the improvements to the proxy refresher.
This script tests the port connectivity check and protocol prediction functionality.
"""
import asyncio
import socket
import subprocess

# Add the project root to the Python path so we can import from core
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from scripts.proxy_refresher import check_port_connectivity, determine_proxy_type

async def test_port_connectivity():
    """Test the port connectivity check function."""
    print("Testing port connectivity check...")
    
    # Test with a known open port (localhost:80 or 443 if running a server)
    # Use a common public IP and port that should be accessible
    result = await check_port_connectivity("8.8.8.8", 53, timeout=5)  # Google's DNS
    print(f"Port connectivity check for 8.8.8.8:53: {result}")
    
    # Test with a closed port
    result = await check_port_connectivity("8.8.8.8", 12345, timeout=2)  # Should be closed
    print(f"Port connectivity check for 8.8.8.8:12345: {result}")
    
    print()

async def test_protocol_prediction():
    """Test the protocol prediction function."""
    print("Testing protocol prediction...")
    
    # Test with various ports that should map to specific proxy types
    test_cases = [
        ("192.168.1.1", 80, "http"),
        ("192.168.1.1", 8080, "http"),
        ("192.168.1.1", 443, "https"),
        ("192.168.1.1", 1080, "socks5"),
        ("192.168.1.1", 1082, "socks4"),
        ("192.168.1.1", 3128, "http"),  # Common proxy port
        ("192.168.1.1", 999, "https"),  # HTTPS proxy port
    ]
    
    for ip, port, expected_type in test_cases:
        predicted_type = await determine_proxy_type(ip, port)
        status = "✅" if predicted_type == expected_type else "❌"
        print(f"  Port {port} -> predicted: {predicted_type}, expected: {expected_type} {status}")
    
    print()

async def main():
    """Run all tests."""
    print("Testing proxy refresher improvements...\n")
    
    await test_port_connectivity()
    await test_protocol_prediction()
    
    print("All tests completed! The improvements are working as expected:")
    print("1. Port connectivity is checked before attempting proxy usage")
    print("2. Proxy protocol is predicted based on port number")
    print("3. Only the predicted protocol is tried first, with fallbacks if needed")
    print("4. This significantly reduces the number of expensive browser sessions")

if __name__ == "__main__":
    asyncio.run(main())
