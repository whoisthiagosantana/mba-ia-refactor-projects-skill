"""Script para popular o banco com dados iniciais"""
import os
import secrets
from datetime import timedelta

from app import create_app
from database import db, transaction
from models.category import Category
from models.constants import (ROLE_ADMIN, ROLE_MANAGER, ROLE_USER, STATUS_CANCELLED, STATUS_DONE,
                              STATUS_IN_PROGRESS, STATUS_PENDING)
from models.task import Task
from models.user import User
from utils.clock import utc_now

USERS = (
    ('joao', 'João Silva', 'joao@email.com', ROLE_ADMIN),
    ('maria', 'Maria Santos', 'maria@email.com', ROLE_USER),
    ('pedro', 'Pedro Oliveira', 'pedro@email.com', ROLE_MANAGER),
)

CATEGORIES = (
    ('backend', 'Backend', 'Tarefas de backend', '#3498db'),
    ('frontend', 'Frontend', 'Tarefas de frontend', '#2ecc71'),
    ('devops', 'DevOps', 'Tarefas de infraestrutura', '#e74c3c'),
    ('bug', 'Bug', 'Correção de bugs', '#e67e22'),
)

# (título, descrição, status, prioridade, usuário, categoria, prazo em dias, tags)
TASKS = (
    ('Implementar autenticação JWT', 'Adicionar autenticação real com JWT', STATUS_PENDING, 1, 'joao', 'backend', -3, None),
    ('Criar tela de login', 'Tela de login responsiva', STATUS_IN_PROGRESS, 2, 'maria', 'frontend', 5, None),
    ('Configurar CI/CD', 'Pipeline com GitHub Actions', STATUS_DONE, 2, 'pedro', 'devops', None, 'devops,ci,github'),
    ('Corrigir bug no filtro de busca', 'Filtro não funciona com caracteres especiais', STATUS_PENDING, 1, 'joao', 'bug', -1, None),
    ('Adicionar paginação na API', 'Endpoints retornam todos os registros', STATUS_PENDING, 3, 'joao', 'backend', 10, None),
    ('Escrever testes unitários', 'Cobertura mínima de 80%', STATUS_PENDING, 2, 'maria', 'backend', None, None),
    ('Documentar API com Swagger', 'Gerar documentação automática', STATUS_CANCELLED, 4, 'pedro', 'backend', None, None),
    ('Refatorar models', 'Melhorar organização dos models', STATUS_IN_PROGRESS, 3, 'maria', 'backend', None, 'refactor,tech-debt'),
    ('Configurar monitoramento', 'Prometheus + Grafana', STATUS_PENDING, 4, 'pedro', 'devops', 20, None),
    ('Melhorar validações de input', 'Usar marshmallow ou pydantic', STATUS_PENDING, 3, 'joao', 'backend', None, 'improvement,validation'),
)


def _create_users():
    """Usa SEED_PASSWORD quando definida; senão gera uma senha por usuário e a mostra uma vez."""
    shared_password = os.getenv('SEED_PASSWORD')
    users, generated = {}, []
    for key, name, email, role in USERS:
        password = shared_password or secrets.token_urlsafe(9)
        user = User(name=name, email=email, role=role)
        user.set_password(password)
        users[key] = user
        if not shared_password:
            generated.append((email, password))
    return users, generated


def seed_data(app):
    with app.app_context():
        users, generated = _create_users()
        categories = {key: Category(name=name, description=description, color=color)
                      for key, name, description, color in CATEGORIES}
        now = utc_now()

        with transaction('Erro ao popular o banco') as session:
            for model in (Task, User, Category):
                session.execute(db.delete(model))
            # flush por item para que os ids sigam a ordem das listas acima
            for record in (*users.values(), *categories.values()):
                session.add(record)
                session.flush()
            for title, description, status, priority, owner, category, days, tags in TASKS:
                session.add(Task(
                    title=title, description=description, status=status, priority=priority,
                    user_id=users[owner].id, category_id=categories[category].id,
                    due_date=now + timedelta(days=days) if days is not None else None,
                    tags=tags,
                ))
                session.flush()

        print("Seed concluído com sucesso!")
        print(f"  {User.count()} usuários")
        print(f"  {Category.count()} categorias")
        print(f"  {Task.count()} tasks")
        if generated:
            print("Senhas geradas (defina SEED_PASSWORD para escolher):")
            for email, password in generated:
                print(f"  {email}: {password}")


if __name__ == '__main__':
    seed_data(create_app())
