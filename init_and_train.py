import os
import sys
from app import app, db
from models import User, TrainingData, TrainingFile
from training import process_training_file
import shutil

def init_and_train():
    with app.app_context():
        # 1. Create tables
        print("Creating database tables...")
        db.create_all()
        
        # 2. Create a default user if not exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            print("Creating admin user...")
            admin = User(username='admin', email='admin@example.com')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Admin user created.")
        else:
            print("Admin user already exists.")
            
        # 3. Prepare the training file
        source_file = '/home/ubuntu/alamal_bank/alamal_bank_data.txt'
        upload_folder = app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        
        unique_filename = "alamal_bank_data_v1.txt"
        dest_path = os.path.join(upload_folder, unique_filename)
        shutil.copy(source_file, dest_path)
        
        # 4. Create TrainingFile record
        training_file = TrainingFile(
            user_id=admin.id,
            filename=unique_filename,
            original_filename='alamal_bank_data.txt',
            file_size=os.path.getsize(dest_path),
            file_type='text/plain',
            status='processing'
        )
        db.session.add(training_file)
        db.session.commit()
        print(f"Training file record created with ID: {training_file.id}")
        
        # 5. Process the file
        print("Processing training file...")
        success = process_training_file(training_file.id)
        
        if success:
            count = TrainingData.query.filter_by(source_name='alamal_bank_data.txt').count()
            print(f"Successfully trained with {count} Q&A pairs about Al-Amal Bank.")
        else:
            print("Failed to process training file.")

if __name__ == "__main__":
    init_and_train()
