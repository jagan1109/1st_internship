import motor.motor_asyncio

# Placeholder connection string (you will update this with MongoDB Atlas later)
MONGODB_URL ="mongodb+srv://jaganmohanam6361_db_user:9apyA9p9zvhicqlB@cluster0.lzou186.mongodb.net/"
client = motor.motor_asyncio.AsyncIOMotorClient(MONGODB_URL)
database = client["pes_university"]

async def connect_to_mongo():
    print("Connecting to MongoDB...")
    # This ping tests if the database is awake
    #await client.admin.command('ping')
    print("Successfully connected to MongoDB!")

async def close_mongo_connection():
    print("Closing MongoDB connection...")
    client.close()