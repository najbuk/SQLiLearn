# SQLiLearn - SQL Injection Learning Platform

An interactive, hands-on platform to learn SQL injection techniques using real MySQL databases in Docker containers.

## 🚀 Quick Start

### Prerequisites
- Docker Desktop installed and running
- Windows OS

### Setup & Run

1. **Start the Application**
   ```bash
   start-docker.bat
   ```
   Wait 30-60 seconds for all containers to initialize.

2. **Access the Platform**
   - Open browser: `http://localhost:5000`
   - Register an account
   - Start learning!

3. **Stop the Application**
   ```bash
   stop-docker.bat
   ```

4. **Restart the Application**
   docker-compose down
   docker-compose up -d --build
   ctrl+shift+R

## 📚 Labs Overview

| Lab | Topic | Difficulty |
|-----|-------|------------|
| 1 | Login Bypass | ⭐ Easy |
| 2 | UNION-Based SQLi | ⭐⭐ Medium |
| 3 | Error-Based SQLi | ⭐⭐ Medium |
| 4 | Boolean Blind SQLi | ⭐⭐⭐ Hard |
| 5 | Time-Based Blind SQLi | ⭐⭐⭐ Hard |
| 6 | Second-Order SQLi | ⭐⭐⭐ Hard |
| 7 | XML Injection | ⭐⭐⭐ Hard |
| 8 | NoSQL-Style SQLi | ⭐⭐⭐ Hard |
| 9 | Advanced UNION | ⭐⭐⭐⭐ Expert |
| 10 | Command Injection | ⭐⭐⭐⭐ Expert |

## 🎯 Features

- **Real MySQL Databases**: Each lab uses an isolated Docker MySQL container
- **11 Containers**: 1 Flask app + 10 MySQL databases
- **Progressive Learning**: Unlock labs by completing previous ones
- **Interactive Tutorials**: Step-by-step guides for each technique
- **Flag System**: Capture flags to prove completion
- **Docker-Based**: Fully containerized, easy to deploy

## 🛠️ Architecture

```
SQLiLearn
├── Flask App (Port 5000)
└── MySQL Databases (Ports 3307-3316)
    ├── Lab 1: login_db
    ├── Lab 2: products_db
    ├── Lab 3: store_db
    ├── Lab 4: users_db
    ├── Lab 5: accounts_db
    ├── Lab 6: profiles_db
    ├── Lab 7: xml_db
    ├── Lab 8: nosql_db
    ├── Lab 9: advanced_db
    └── Lab 10: system_db
```

## 📖 How to Use

1. **Register/Login** - Create an account on the platform
2. **Select a Lab** - Start with Lab 1 (Login Bypass)
3. **Read Tutorial** - Learn the SQL injection technique
4. **Practice** - Try payloads on the vulnerable application
5. **Get Flag** - Successfully exploit to reveal the flag
6. **Progress** - Unlock and move to the next lab

## 🔧 Troubleshooting

**Containers won't start?**
- Ensure Docker Desktop is running
- Check ports 5000, 3307-3316 are available
- Run: `docker-compose down` then `start-docker.bat`

**Can't access localhost:5000?**
- Wait 30-60 seconds after starting
- Check container status: `docker ps`
- View logs: `docker-compose logs sqlilearn-app`

**Database connection errors?**
- All MySQL containers must be healthy (green)
- Check: `docker ps` - status should show "(healthy)"
- Restart if needed: `docker-compose restart`

## ⚠️ Security Notice

**FOR EDUCATIONAL PURPOSES ONLY**

This platform is intentionally vulnerable for learning. Never:
- Deploy to production environments
- Expose to the internet
- Use techniques on unauthorized systems

Practice ethical hacking principles and only test on systems you own or have permission to test.

## 📝 Lab Solutions

See `answer.md` for complete solutions and payloads for all 10 labs.

## 🐳 Docker Commands

```bash
# View all containers
docker ps

# View logs
docker-compose logs -f

# Restart specific container
docker-compose restart lab1-vulnerable

# Connect to database directly
docker exec -it lab1-login-bypass mysql -uwebapp -pwebapp123 login_db

# Stop all containers
docker-compose down

# Remove all data (reset)
docker-compose down -v
```

## 🎓 Learning Path

1. Complete labs in order (1 → 10)
2. Read tutorials before attempting
3. Try to solve without looking at answers first
4. Review `answer.md` if stuck
5. Understand WHY the payload works
6. Practice defensive coding to prevent SQLi

## 📊 Progress Tracking

The platform automatically tracks:
- Labs completed
- Flags captured
- Time spent per lab
- Overall progress percentage

View your progress on the Dashboard.

## 🤝 Support

For issues or questions:
1. Check troubleshooting section above
2. Review Docker logs for errors
3. Verify all containers are healthy
4. Restart containers if needed

---

**Happy Learning! Master SQL Injection Safely.** 🎓🔐
