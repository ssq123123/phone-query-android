# 使用官方Kivy/Buildozer Docker镜像
FROM kivy/buildozer:latest

# 设置工作目录
WORKDIR /app

# 复制项目文件
COPY . /app/

# 安装额外的Python依赖
RUN pip install phone

# 设置构建脚本
RUN chmod +x /app/docker_build.sh

# 默认构建命令
CMD ["buildozer", "android", "debug"]