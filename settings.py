from library import *


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///supplyChain.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'super_secret_key'  # Change this in production
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Define the path to static/uploads
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')

# Create the directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
db = SQLAlchemy(app)

AWS_ACCESS_KEY = ""
AWS_SECRET_KEY = ""
AWS_REGION = ""

S3_BUCKET_NAME = "consulting-agrozee-spm"

s3_client = boto3.client(
    's3',
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=AWS_REGION
)

USERS = {
    "milletsnowsales@gmail.com": "milletsnowsales*123",
    "a.varun@harvestplus.solutions": "harvestplus.solutions*123",
    "agrozeeorganics2021@gmail.com": "agrozeeorganics2021*123"
}