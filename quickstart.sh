#!/bin/bash
# Quick Start Guide for Autonomous Drone RL System

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║   AUTONOMOUS DRONE RL SYSTEM - QUICK START                    ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Navigate to project
cd /Users/narith/Desktop/drone-rl/ || exit 1

echo -e "${BLUE}1. VERIFY INSTALLATION${NC}"
echo "   Checking all tests pass..."
python3 test_simulator.py >/dev/null 2>&1 && echo "   ✓ Simulator test passed" || echo "   ✗ Simulator test failed"
python3 test_sensors.py >/dev/null 2>&1 && echo "   ✓ Sensors test passed" || echo "   ✗ Sensors test failed"
python3 test_env.py >/dev/null 2>&1 && echo "   ✓ Environment test passed" || echo "   ✗ Environment test failed"
python3 test_policy.py >/dev/null 2>&1 && echo "   ✓ Policy test passed" || echo "   ✗ Policy test failed"
python3 test_control.py >/dev/null 2>&1 && echo "   ✓ Control test passed" || echo "   ✗ Control test failed"
python3 test_training.py >/dev/null 2>&1 && echo "   ✓ Training test passed" || echo "   ✗ Training test failed"
echo ""

echo -e "${BLUE}2. TRAINING OPTIONS${NC}"
echo ""
echo "   Quick Test (5 min):"
echo "   $ python3 main.py --episodes 50 --max-steps 100"
echo ""
echo "   Standard Training (1 hour):"
echo "   $ python3 main.py --episodes 1000 --max-steps 500"
echo ""
echo "   Extended Training (6 hours):"
echo "   $ python3 main.py --episodes 5000 --max-steps 500"
echo ""
echo "   SITL Mode:"
echo "   $ python3 main.py --mode sitl --episodes 1000 --async"
echo ""
echo "   Real Drone:"
echo "   $ python3 main.py --mode real --episodes 100 --async"
echo ""

echo -e "${BLUE}3. MONITORING${NC}"
echo "   Watch training in real-time:"
echo "   $ tail -f drone_rl.log"
echo ""
echo "   Check results after training:"
echo "   $ ls -lh checkpoints/"
echo "   $ tail -30 drone_rl.log"
echo ""

echo -e "${BLUE}4. EVALUATE TRAINED AGENT${NC}"
echo "   $ python3 -c \"\
from training.train import evaluate_agent
from policy import PPOAgent
from env import DroneEnv
agent = PPOAgent()
agent.load('checkpoints/agent_final.pt')
results = evaluate_agent(agent, DroneEnv(), num_episodes=10)
print(f'Mean reward: {results[\"mean_reward\"]:.2f}')
\""
echo ""

echo -e "${GREEN}✓ System ready for training!${NC}"
echo ""
echo "   Run: python3 main.py"
echo ""

