"""
Initialize database with strategy templates and sample data.
Run this once to set up the database.
"""
from utils.database import Database
from utils.strategy_templates import initialize_strategy_templates

def main():
    print("🔧 Initializing database...")
    
    db = Database()
    
    # Initialize strategy templates
    print("📝 Adding strategy templates...")
    initialize_strategy_templates(db)
    
    print("✅ Database initialization complete!")
    print("\n📊 Available strategy templates:")
    
    templates = db.get_strategy_templates()
    for i, template in enumerate(templates, 1):
        print(f"  {i}. {template['name']} ({template['difficulty_level']}) - {template['category']}")

if __name__ == "__main__":
    main()
