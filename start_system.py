#!/usr/bin/env python3
"""
智慧英语学习伙伴系统启动脚本
启动AI引擎、后端API服务和前端应用
"""

import os
import sys
import subprocess
import time
import signal
import threading
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def print_banner():
    """打印系统启动横幅"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║         🤖 智慧英语学习伙伴系统 🎓                           ║
    ║                                                              ║
    ║    AI驱动的个性化英语学习平台                                ║
    ║    超越工具，成为智慧学习伙伴                                ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_dependencies():
    """检查系统依赖"""
    print("🔍 检查系统依赖...")
    
    # 检查Python版本
    if sys.version_info < (3, 8):
        print("❌ 需要Python 3.8或更高版本")
        return False
    
    # 检查必要的目录
    required_dirs = ['backend', 'frontend', 'ai-engine']
    for dir_name in required_dirs:
        if not os.path.exists(dir_name):
            print(f"❌ 缺少必要目录: {dir_name}")
            return False
    
    print("✅ 系统依赖检查通过")
    return True

def install_python_dependencies():
    """安装Python依赖"""
    print("📦 安装Python依赖...")
    
    try:
        subprocess.run([
            sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
        ], check=True, capture_output=True)
        print("✅ Python依赖安装完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Python依赖安装失败: {e}")
        return False

def install_node_dependencies():
    """安装Node.js依赖"""
    print("📦 安装Node.js依赖...")
    
    try:
        # 检查是否在frontend目录
        frontend_dir = project_root / 'frontend'
        if frontend_dir.exists():
            os.chdir(frontend_dir)
            subprocess.run(['npm', 'install'], check=True, capture_output=True)
            os.chdir(project_root)
            print("✅ Node.js依赖安装完成")
            return True
        else:
            print("⚠️  未找到frontend目录，跳过Node.js依赖安装")
            return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Node.js依赖安装失败: {e}")
        return False

def start_backend():
    """启动后端API服务"""
    print("🚀 启动后端API服务...")
    
    try:
        # 切换到backend目录
        backend_dir = project_root / 'backend'
        os.chdir(backend_dir)
        
        # 启动FastAPI服务
        process = subprocess.Popen([
            sys.executable, '-m', 'uvicorn', 'main:app',
            '--host', '0.0.0.0',
            '--port', '8000',
            '--reload'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # 等待服务启动
        time.sleep(3)
        
        if process.poll() is None:
            print("✅ 后端API服务启动成功 (http://localhost:8000)")
            return process
        else:
            print("❌ 后端API服务启动失败")
            return None
            
    except Exception as e:
        print(f"❌ 启动后端服务时出错: {e}")
        return None
    finally:
        os.chdir(project_root)

def start_frontend():
    """启动前端应用"""
    print("🚀 启动前端应用...")
    
    try:
        # 切换到frontend目录
        frontend_dir = project_root / 'frontend'
        os.chdir(frontend_dir)
        
        # 启动React开发服务器
        process = subprocess.Popen([
            'npm', 'start'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # 等待服务启动
        time.sleep(5)
        
        if process.poll() is None:
            print("✅ 前端应用启动成功 (http://localhost:3000)")
            return process
        else:
            print("❌ 前端应用启动失败")
            return None
            
    except Exception as e:
        print(f"❌ 启动前端应用时出错: {e}")
        return None
    finally:
        os.chdir(project_root)

def check_services():
    """检查服务状态"""
    print("🔍 检查服务状态...")
    
    import requests
    
    # 检查后端服务
    try:
        response = requests.get('http://localhost:8000/health', timeout=5)
        if response.status_code == 200:
            print("✅ 后端API服务运行正常")
        else:
            print("⚠️  后端API服务响应异常")
    except requests.exceptions.RequestException:
        print("❌ 后端API服务无法访问")
    
    # 检查前端服务
    try:
        response = requests.get('http://localhost:3000', timeout=5)
        if response.status_code == 200:
            print("✅ 前端应用运行正常")
        else:
            print("⚠️  前端应用响应异常")
    except requests.exceptions.RequestException:
        print("❌ 前端应用无法访问")

def signal_handler(signum, frame):
    """信号处理器"""
    print("\n🛑 收到停止信号，正在关闭服务...")
    sys.exit(0)

def main():
    """主函数"""
    print_banner()
    
    # 注册信号处理器
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 检查依赖
    if not check_dependencies():
        print("❌ 系统依赖检查失败，请检查环境配置")
        sys.exit(1)
    
    # 安装依赖
    if not install_python_dependencies():
        print("❌ Python依赖安装失败")
        sys.exit(1)
    
    if not install_node_dependencies():
        print("❌ Node.js依赖安装失败")
        sys.exit(1)
    
    # 启动服务
    backend_process = None
    frontend_process = None
    
    try:
        # 启动后端
        backend_process = start_backend()
        if not backend_process:
            print("❌ 后端服务启动失败")
            sys.exit(1)
        
        # 启动前端
        frontend_process = start_frontend()
        if not frontend_process:
            print("❌ 前端应用启动失败")
            sys.exit(1)
        
        # 检查服务状态
        time.sleep(2)
        check_services()
        
        print("\n🎉 系统启动完成！")
        print("📱 前端应用: http://localhost:3000")
        print("🔧 后端API: http://localhost:8000")
        print("📚 API文档: http://localhost:8000/docs")
        print("\n按 Ctrl+C 停止服务")
        
        # 保持运行
        while True:
            time.sleep(1)
            
            # 检查进程状态
            if backend_process and backend_process.poll() is not None:
                print("❌ 后端服务意外停止")
                break
                
            if frontend_process and frontend_process.poll() is not None:
                print("❌ 前端应用意外停止")
                break
    
    except KeyboardInterrupt:
        print("\n🛑 用户中断，正在关闭服务...")
    
    finally:
        # 清理进程
        if backend_process:
            print("🛑 停止后端服务...")
            backend_process.terminate()
            backend_process.wait()
        
        if frontend_process:
            print("🛑 停止前端应用...")
            frontend_process.terminate()
            frontend_process.wait()
        
        print("✅ 所有服务已停止")

if __name__ == "__main__":
    main()