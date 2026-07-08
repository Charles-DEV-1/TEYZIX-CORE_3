from enterprise_api import create_app
from enterprise_api.extensions import db, bcrypt
from enterprise_api.models.user import User, Role
from enterprise_api.models.product import Product


app = create_app()


def upsert_user(email: str, password: str, role: str = Role.USER.value):
    user = User.query.filter_by(email=email).first()
    password_hash = bcrypt.generate_password_hash(password).decode()
    if user:
        user.password = password_hash
        user.role = role
        user.verified = True
        user.active = True
        return user
    user = User(email=email, password=password_hash, role=role, verified=True, active=True)
    db.session.add(user)
    return user


def upsert_product(name: str, description: str, price: float, stock: int):
    product = Product.query.filter_by(name=name).first()
    if product:
        product.description = description
        product.price = price
        product.stock = stock
        return product
    product = Product(name=name, description=description, price=price, stock=stock)
    db.session.add(product)
    return product


def seed():
    with app.app_context():
        db.create_all()
        upsert_user('admin@example.com', 'Admin123!', Role.ADMIN.value)
        for i in range(5):
            upsert_user(f'user{i}@example.com', 'User1234', Role.USER.value)
        db.session.commit()
        for i in range(10):
            upsert_product(f'Product {i}', 'Sample product', 9.99 + i, 10 + i)
        db.session.commit()
        print('Seed complete.')
        print('Admin login: admin@example.com / Admin123!')


if __name__ == '__main__':
    seed()
