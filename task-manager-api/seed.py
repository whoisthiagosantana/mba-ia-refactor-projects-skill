"""Script para popular o banco com dados iniciais. Apaga os dados existentes."""
import os
import secrets
from datetime import timedelta

from app import create_app
from database import db
from models.category import Category
from models.constants import ROLE_ADMIN, ROLE_MANAGER, ROLE_USER
from models.task import Task
from models.user import User
from utils.clock import utc_now

USERS = (
    ('João Silva', 'joao@email.com', ROLE_ADMIN),
    ('Maria Santos', 'maria@email.com', ROLE_USER),
    ('Pedro Oliveira', 'pedro@email.com', ROLE_MANAGER),
)

CATEGORIES = (
    ('Backend', 'Tarefas de backend', '#3498db'),
    ('Frontend', 'Tarefas de frontend', '#2ecc71'),
    ('DevOps', 'Tarefas de infraestrutura', '#e74c3c'),
    ('Bug', 'Correção de bugs', '#e67e22'),
)

# título, descrição, status, prioridade, índice do usuário, índice da categoria, prazo em dias, tags
TASKS = (
    ('Implementar autenticação JWT', 'Adicionar autenticação real com JWT', 'pending', 1, 0, 0, -3, None),
    ('Criar tela de login', 'Tela de login responsiva', 'in_progress', 2, 1, 1, 5, None),
    ('Configurar CI/CD', 'Pipeline com GitHub Actions', 'done', 2, 2, 2, None, 'devops,ci,github'),
    ('Corrigir bug no filtro de busca', 'Filtro não funciona com caracteres especiais', 'pending', 1, 0, 3, -1, None),
    ('Adicionar paginação na API', 'Endpoints retornam todos os registros', 'pending', 3, 0, 0, 10, None),
    ('Escrever testes unitários', 'Cobertura mínima de 80%', 'pending', 2, 1, 0, None, None),
    ('Documentar API com Swagger', 'Gerar documentação automática', 'cancelled', 4, 2, 0, None, None),
    ('Refatorar models', 'Melhorar organização dos models', 'in_progress', 3, 1, 0, None, 'refactor,tech-debt'),
    ('Configurar monitoramento', 'Prometheus + Grafana', 'pending', 4, 2, 2, 20, None),
    ('Melhorar validações de input', 'Usar marshmallow ou pydantic', 'pending', 3, 0, 0, None,
     'improvement,validation'),
)


def _password_for(role):
    """Senha do ambiente; sem a variável, gera uma e a mostra uma única vez."""
    variable = 'SEED_ADMIN_PASSWORD' if role == ROLE_ADMIN else 'SEED_USER_PASSWORD'
    password = os.getenv(variable)
    if password:
        return password, False
    return secrets.token_urlsafe(12), True


def seed_data(app=None):
    app = app or create_app()
    with app.app_context():
        for model in (Task, User, Category):
            db.session.execute(db.delete(model))

        users, generated = [], []
        for name, email, role in USERS:
            user = User(name=name, email=email, role=role)
            password, is_random = _password_for(role)
            user.set_password(password)
            users.append(user)
            if is_random:
                generated.append((email, password))

        categories = [Category(name=name, description=description, color=color)
                      for name, description, color in CATEGORIES]

        # ids previsíveis: cada registro é gravado na ordem declarada
        for entity in (*users, *categories):
            db.session.add(entity)
            db.session.flush()

        now = utc_now()
        tasks = []
        for title, description, status, priority, user_index, category_index, days, tags in TASKS:
            task = Task(title=title, description=description, status=status, priority=priority,
                        user_id=users[user_index].id, category_id=categories[category_index].id,
                        due_date=None if days is None else now + timedelta(days=days), tags=tags)
            db.session.add(task)
            db.session.flush()
            tasks.append(task)
        db.session.commit()

        print("Seed concluído com sucesso!")
        print(f"  {len(users)} usuários")
        print(f"  {len(categories)} categorias")
        print(f"  {len(tasks)} tasks")
        for email, password in generated:
            print(f"  senha gerada para {email}: {password}")


if __name__ == '__main__':
    seed_data()
