from .database import engine
from .models import Base


Base.metadata.create_all(engine)

print("表结构检查完成")