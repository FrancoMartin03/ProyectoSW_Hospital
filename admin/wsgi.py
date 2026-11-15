from src.web import create_app

app = create_app(env_name='production')  

if __name__ == "__main__":
    app.run()