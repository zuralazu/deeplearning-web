import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from werkzeug.utils import secure_filename
import torch
import torch.nn as nn
import timm
from torchvision import transforms
from PIL import Image
import numpy as np
import time
import random
import traceback # Import traceback untuk logging error yang lebih baik

app = Flask(__name__)

# Folder upload
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Pastikan folder upload ada
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Informasi detail tentang setiap ras kucing
breed_info = {
    'Abyssinian': 'Kucing Abyssinian adalah ras yang sangat aktif dan cerdas. Mereka sangat suka bermain dan mengeksplorasi lingkungan sekitar. Bulu mereka pendek dan berwarna coklat kemerahan (ruddy), memberi mereka tampilan seperti kucing liar. Abyssinian sangat sosial dan cenderung dekat dengan pemiliknya, namun tidak terlalu suka digendong.',
    
    'American Bobtail': 'Kucing American Bobtail dikenal dengan ekor pendeknya yang unik. Mereka sangat ramah, cerdas, dan mudah dilatih. Mereka cenderung menyukai interaksi dengan manusia dan hewan lain. American Bobtail sangat lincah dan suka bermain, sangat cocok untuk keluarga dengan anak-anak.',
    
    'American Curl': 'American Curl dikenal dengan bentuk telinganya yang unik melengkung ke belakang. Mereka sangat penyayang, suka bermain, dan sangat menempel pada pemiliknya. Ras ini cocok untuk keluarga karena sifatnya yang ramah dan dapat beradaptasi dengan baik dengan anak-anak dan hewan peliharaan lain.',
    
    'American Shorthair': 'Kucing American Shorthair adalah salah satu ras kucing yang sangat populer di Amerika. Mereka memiliki tubuh yang kekar dan bulu pendek yang mudah dirawat. Mereka sangat ramah, independen, dan cenderung tidak terlalu manja. Kucing ini sangat cocok untuk hidup di berbagai lingkungan dan memiliki umur yang panjang.',
    
    'American Wirehair': 'American Wirehair memiliki bulu pendek dan kasar dengan tekstur seperti kawat (wire), yang merupakan hasil mutasi genetik. Mereka memiliki temperamen yang tenang, penyayang, dan sangat cocok untuk keluarga. Ras ini cukup jarang dan berasal dari mutasi spontan yang terjadi di Amerika Serikat pada tahun 1960-an.',
    
    'Balinese': 'Kucing Balinese adalah varian dari kucing Siamese dengan bulu panjang. Mereka sangat vokal dan suka berinteraksi dengan pemiliknya. Balinese memiliki kepribadian yang ramah, cerdas, dan penuh kasih sayang. Mereka sangat loyal dan senang diajak bermain. Bulu panjang mereka yang halus membutuhkan perawatan rutin.',
    
    'Bengal': 'Kucing Bengal dikenal karena bulu eksotisnya yang mirip dengan macan tutul. Mereka adalah kucing yang penuh energi, sangat aktif, dan suka bermain. Mereka juga cerdas dan mudah dilatih, tetapi bisa sedikit mandiri. Mereka cocok untuk pemilik yang bisa memberikan perhatian dan aktivitas fisik yang cukup.',
    
    'Birman': 'Kucing Birman memiliki bulu panjang yang lembut dan mata biru cerah yang memukau dengan "sarung tangan" putih di keempat kakinya. Mereka sangat ramah, penuh kasih sayang, dan senang berada di dekat pemiliknya. Birman adalah kucing yang tenang dan sangat cocok untuk keluarga atau individu yang menginginkan kucing dengan temperamen yang lembut.',
    
    'Bombay': 'Kucing Bombay dikenal dengan bulu hitam legam yang mengkilap dan mata yang bersinar kuning atau tembaga. Mereka sangat sosial dan penuh perhatian, sangat suka berinteraksi dengan manusia. Bombay adalah kucing yang mudah dijaga, namun mereka cenderung sangat setia kepada pemiliknya. Ras ini diciptakan untuk menyerupai panther mini.',
    
    'British Shorthair': 'Kucing British Shorthair memiliki tubuh besar dan bulu tebal yang lembut dengan warna biru-abu yang populer. Mereka cenderung pendiam, mandiri, dan tidak terlalu suka diganggu. British Shorthair sangat cocok bagi mereka yang ingin kucing yang tidak terlalu manja, namun tetap ramah dan penyayang. Mereka dikenal dengan ekspresi wajah "tersenyum".',
    
    'Burmese': 'Kucing Burmese memiliki bulu pendek dan halus serta mata kuning cerah yang memikat. Mereka sangat sosial, suka berada di sekitar pemiliknya, dan sangat aktif. Burmese sangat cerdas dan bisa diajari berbagai trik. Mereka sangat cocok bagi pemilik yang ingin kucing yang ramah dan menyukai interaksi. Mereka sering disebut "kucing velcro" karena selalu ingin dekat dengan pemiliknya.',
    
    'Burmilla': 'Burmilla berasal dari persilangan tidak sengaja antara Burmese dan Chinchilla Persian. Mereka memiliki bulu pendek hingga menengah dengan ujung berwarna (tipped) yang memberikan penampilan berkilau. Burmilla sangat ramah, suka bermain, dan penyayang. Mereka cenderung memiliki sifat yang menyenangkan dan mudah bergaul dengan anak-anak dan hewan peliharaan lain.',
    
    'Chartreux': 'Kucing Chartreux berasal dari Prancis, dengan bulu tebal dan berwarna biru abu-abu. Mereka memiliki temperamen yang tenang, cerdas, dan penuh kasih sayang. Kucing ini sangat penyayang dan cenderung sangat loyal terhadap pemiliknya, menjadikannya teman yang sangat baik. Chartreux terkenal dengan "senyum" mereka dan sifat mereka yang pendiam namun penuh perhatian.',
    
    'Cornish Rex': 'Cornish Rex memiliki bulu pendek, sangat bergelombang, dan lembut yang hanya terdiri dari undercoat halus. Mereka sangat aktif, suka bermain, dan sangat cerdas. Cornish Rex tetap suka bermain bahkan di usia tua dan sangat suka melompat ke tempat tinggi. Mereka sangat dekat dengan manusia dan sering mencari kehangatan di dekat tubuh pemiliknya.',
    
    'Devon Rex': 'Kucing Devon Rex memiliki bulu yang sangat lembut dan keriting, serta telinga besar yang mencolok. Mereka sangat ramah, suka berinteraksi, dan sangat aktif. Devon Rex adalah kucing yang penuh energi, cerdas, dan suka bermain, serta sangat suka mendapatkan perhatian dari pemiliknya. Mereka sering disebut sebagai "kucing monyet" karena perilaku mereka yang nakal dan suka memanjat.',
    
    'Egyptian Mau': 'Kucing Egyptian Mau memiliki pola spotted (berbintik) alami dan merupakan salah satu ras kucing domestik tercepat. Mereka sangat cepat dan lincah, serta cerdas dan penuh rasa ingin tahu. Ras ini dikenal sangat vokal dan sosial, serta bisa beradaptasi dengan berbagai lingkungan, termasuk rumah dengan banyak orang.',
    
    'European Burmese': 'European Burmese sangat mirip dengan Burmese Amerika namun dengan standar penampilan yang sedikit berbeda. Mereka memiliki tubuh yang lebih ramping dan hidung yang lebih lurus. Seperti sepupunya dari Amerika, European Burmese sangat sosial, suka berinteraksi dengan pemiliknya, dan memiliki kepribadian yang hangat dan penuh kasih sayang.',
    
    'Exotic Shorthair': 'Kucing Exotic Shorthair adalah varian dari Persian, dengan tubuh gemuk dan bulu pendek yang mudah dirawat. Mereka sangat ramah, penyayang, dan tidak suka diganggu. Mereka memiliki sifat yang tenang dan lebih suka duduk dekat dengan pemiliknya daripada berlari-lari. Sering disebut sebagai "Persian dalam pakaian piyama" karena kepribadiannya yang mirip dengan Persian.',
    
    'Havana Brown': 'Havana Brown memiliki bulu coklat solid yang mengkilap dan mata hijau cerah. Mereka sangat cerdas, ingin tahu, dan suka berinteraksi dengan manusia. Ras ini cukup langka dan dikenal dengan kebiasaannya menyentuh benda-benda dengan kaki depannya untuk mengeksplorasi lingkungan. Havana Brown sangat menyukai perhatian dan kehangatan dari pemiliknya.',
    
    'Himalayan': 'Kucing Himalayan memiliki bulu panjang yang indah dan mata biru cerah, merupakan hasil persilangan antara Persian dan Siamese. Mereka sangat suka berada di dekat pemiliknya dan cenderung sangat sosial. Mereka juga memiliki sifat yang lembut dan tenang, membuat mereka sangat cocok untuk tinggal di rumah dengan keluarga atau individu yang mencari kucing yang lebih santai.',
    
    'Japanese Bobtail': 'Kucing Japanese Bobtail terkenal dengan ekornya yang pendek dan berbulu lebat seperti pompom. Mereka adalah kucing yang aktif, cerdas, dan sangat sosial. Ras ini sangat suka bermain dan berinteraksi dengan manusia. Mereka adalah teman yang setia dan suka menjadi pusat perhatian. Di Jepang, Japanese Bobtail dianggap membawa keberuntungan.',
    
    'Javanese': 'Javanese adalah varian dari Balinese dengan lebih banyak variasi warna. Mereka memiliki bulu menengah hingga panjang yang halus dan tubuh yang ramping seperti Siamese. Javanese sangat cerdas, vokal, dan suka berinteraksi dengan pemiliknya. Mereka sangat energik dan tetap bermain seperti anak kucing bahkan saat dewasa.',
    
    'Korat': 'Korat berasal dari Thailand dan dianggap sebagai simbol keberuntungan. Mereka memiliki bulu pendek berwarna biru-perak yang mengkilap dan mata hijau cerah yang besar. Korat sangat setia, cerdas, dan penyayang. Mereka cukup sensitif dan lebih memilih lingkungan yang tenang. Di Thailand, Korat sering diberikan sebagai hadiah untuk pasangan baru.',
    
    'LaPerm': 'LaPerm dikenal dengan bulu keriting yang unik dan alami hasil dari mutasi genetik. Mereka dapat memiliki bulu panjang atau pendek yang sangat keriting. LaPerm sangat ramah, suka bermain, dan penuh kasih sayang. Ras ini cukup langka dan sangat suka berada di dekat manusia, sering mencari perhatian dan kehangatan.',
    
    'Maine Coon': 'Kucing Maine Coon adalah salah satu ras kucing terbesar dengan bulu tebal dan ekor panjang berbulu lebat. Mereka sangat ramah, sosial, dan penuh kasih sayang. Maine Coon sangat cocok untuk keluarga dengan anak-anak dan hewan peliharaan lain karena mereka memiliki sifat yang mudah bergaul. Mereka sering disebut "gentle giants" karena ukurannya yang besar namun temperamennya yang lembut.',
    
    'Manx': 'Kucing Manx memiliki ekor yang sangat pendek atau bahkan tidak ada sama sekali karena mutasi genetik alami. Mereka sangat ramah, cerdas, dan penuh rasa ingin tahu. Manx sangat sosial dan dapat beradaptasi dengan baik dalam lingkungan rumah tangga yang sibuk. Mereka berasal dari Pulau Man dan sering dikatakan memiliki kepribadian seperti anjing.',
    
    'Munchkin': 'Munchkin terkenal dengan kaki pendeknya yang disebabkan oleh mutasi genetik alami. Meskipun memiliki kaki pendek, mereka sangat lincah dan aktif. Munchkin sangat ramah, suka bermain, dan memiliki kepribadian yang menyenangkan. Mereka sangat sosial dan menikmati keberadaan manusia dan hewan peliharaan lain.',
    
    'Nebelung': 'Nebelung memiliki bulu panjang berwarna biru-abu yang indah dan tubuh yang ramping namun berotot. Mereka cenderung pemalu dengan orang asing tetapi sangat setia dan penyayang terhadap keluarganya. Nebelung menyukai rutinitas dan lebih memilih lingkungan yang tenang dan stabil. Nama Nebelung berasal dari bahasa Jerman yang berarti "makhluk dari kabut".',
    
    'Norwegian Forest Cat': 'Kucing Norwegian Forest adalah kucing besar dengan bulu panjang yang tebal dan tahan air. Mereka sangat kuat, lincah, dan dapat bertahan di iklim dingin. Ras ini sangat mandiri, namun tetap ramah dan dapat berinteraksi dengan pemiliknya, serta sangat suka bermain. Mereka adalah pemanjat yang hebat dengan cakar kuat yang memungkinkan mereka mendaki pohon dengan mudah.',
    
    'Ocicat': 'Kucing Ocicat mirip dengan kucing liar seperti ocelot, namun sepenuhnya domestik dan tidak memiliki darah kucing liar. Mereka memiliki bulu yang pendek dan pola spotted yang eksotis. Ocicat sangat aktif, penuh energi, dan suka berinteraksi dengan manusia. Mereka sangat cocok untuk keluarga atau individu yang ingin kucing yang cerdas dan penuh semangat.',
    
    'Oriental': 'Kucing Oriental memiliki tubuh ramping, kaki panjang, dan telinga besar seperti Siamese, tetapi tersedia dalam lebih dari 300 variasi warna dan pola. Mereka sangat vokal, energik, dan sangat terikat dengan pemiliknya. Oriental sangat cerdas dan membutuhkan banyak stimulasi mental dan interaksi. Mereka sering disebut sebagai "anjing dalam tubuh kucing" karena keterikatan mereka pada manusia.',
    
    'Persian': 'Kucing Persia memiliki bulu panjang dan wajah datar yang khas. Mereka sangat tenang, suka kenyamanan, dan cenderung tidak terlalu aktif. Persia sangat cocok untuk individu yang mencari kucing yang lebih santai dan manja. Bulu panjang mereka membutuhkan perawatan harian untuk mencegah kusut. Mereka lebih menyukai lingkungan yang tenang dan stabil.',
    
    'Pixiebob': 'Pixiebob memiliki penampilan seperti kucing liar dengan bulu pendek hingga menengah, sering memiliki ekor pendek dan jari-jari polidaktil (memiliki jari lebih dari normal). Meskipun terlihat seperti kucing liar, mereka sangat ramah dan suka bermain. Pixiebob sangat setia dan sering menunjukkan keterikatan yang kuat dengan keluarganya.',
    
    'Ragamuffin': 'Ragamuffin adalah kucing besar dengan bulu panjang yang tebal dan lembut. Mereka memiliki temperamen yang sangat lembut dan penyayang, sering menjadi sangat terikat dengan pemiliknya. Ragamuffin terkenal dengan sifatnya yang sangat santai saat digendong, bahkan akan merilekskan tubuhnya seperti boneka kain (ragdoll). Mereka sangat cocok untuk keluarga dengan anak-anak.',
    
    'Ragdoll': 'Kucing Ragdoll dikenal dengan sifatnya yang tenang dan lembut. Mereka sangat ramah, suka berada di dekat pemiliknya, dan memiliki kecenderungan untuk mengikuti pemiliknya ke mana pun mereka pergi. Ras ini sangat cocok untuk keluarga dengan anak-anak. Nama "Ragdoll" berasal dari kecenderungan mereka untuk benar-benar santai saat digendong.',
    
    'Russian Blue': 'Kucing Russian Blue memiliki bulu biru abu-abu yang mengkilap dan mata hijau cerah. Mereka sangat cerdas, pendiam, dan sangat setia kepada pemiliknya. Russian Blue sangat suka bermain dan sangat mudah beradaptasi dengan perubahan. Mereka cenderung pemalu dengan orang asing tetapi sangat penyayang dengan keluarganya sendiri.',
    
    'Savannah': 'Savannah adalah hasil persilangan antara kucing domestik dan serval (kucing liar Afrika). Mereka memiliki bulu pendek dengan pola spotted yang eksotis dan ukuran tubuh yang besar. Savannah sangat cerdas, energik, dan membutuhkan banyak stimulasi. Mereka dapat dilatih untuk berjalan dengan tali kekang dan sering menunjukkan loyalitas seperti anjing.',
    
    'Scottish Fold': 'Kucing Scottish Fold dikenal dengan telinga yang terlipat ke depan karena mutasi genetik. Mereka sangat ramah, tenang, dan mudah bergaul. Scottish Fold sangat menyukai perhatian dan bisa menjadi teman yang sangat baik di rumah. Mereka sering duduk dengan posisi "Buddha" yang lucu, berdiri di atas kaki belakang mereka.',
    
    'Selkirk Rex': 'Selkirk Rex dikenal dengan bulu keriting yang tebal dan lembut, tersedia dalam variasi panjang dan pendek. Mereka memiliki tubuh yang besar dan kekar. Selkirk Rex sangat penyayang, santai, dan toleran, menjadikannya teman yang baik untuk anak-anak. Mereka sangat adaptif dan dapat hidup bahagia dalam berbagai lingkungan rumah tangga.',
    
    'Siamese': 'Kucing Siamese terkenal dengan suara yang vokal, kepribadian yang cerdas, dan sangat loyal kepada pemiliknya. Mereka memiliki bulu pendek dengan warna point khas pada wajah, telinga, kaki, dan ekor. Siamese sangat aktif dan suka berinteraksi. Mereka sangat cocok untuk individu yang ingin kucing yang cerewet dan penuh kasih sayang.',
    
    'Siberian': 'Kucing Siberian adalah kucing besar dengan bulu panjang yang tebal dan tubuh kekar. Mereka sangat ramah, suka bermain, dan sangat aktif. Siberian sangat cocok untuk keluarga yang memiliki ruang lebih besar dan membutuhkan kucing yang dapat beradaptasi dengan banyak aktivitas di rumah. Menariknya, banyak orang alergi yang menemukan bahwa mereka dapat menoleransi Siberian.',
    
    'Singapura': 'Singapura adalah salah satu ras kucing terkecil dengan bulu coklat kekuningan berticked (setiap helai memiliki beberapa band warna). Meskipun kecil, mereka sangat energik, suka bermain, dan sangat ingin tahu. Singapura sangat sosial dan menyukai perhatian dari pemiliknya. Mereka berasal dari Singapura dan juga dikenal sebagai "Pusa Sama" (kucing saluran).',
    
    'Snowshoe': 'Snowshoe adalah ras yang relatif baru, merupakan persilangan antara Siamese dan American Shorthair. Mereka memiliki bulu pendek dengan pola point seperti Siamese dan kaki putih yang menjadi ciri khasnya. Snowshoe sangat ramah, cerdas, dan suka bermain. Mereka biasanya sangat vokal dan menikmati berinteraksi dengan pemiliknya.',
    
    'Somali': 'Somali adalah versi bulu panjang dari Abyssinian. Mereka memiliki bulu panjang yang indah dengan pola ticked (setiap rambut memiliki beberapa band warna) dan ekor berbulu lebat. Somali sangat aktif, cerdas, dan penuh rasa ingin tahu. Mereka sangat sosial dan menikmati keberadaan manusia, tetapi juga membutuhkan banyak ruang untuk bermain dan menjelajah.',
    
    'Sphynx': 'Kucing Sphynx dikenal dengan penampilannya yang tanpa bulu, meskipun sebenarnya mereka sering memiliki lapisan tipis seperti bulu halus. Mereka sangat penyayang, energik, dan selalu ingin berada di dekat manusia untuk kehangatan. Sphynx sangat cerdas dan suka bermain. Mereka membutuhkan perawatan kulit khusus dan harus dijaga tetap hangat.',
    
    'Tonkinese': 'Tonkinese adalah hasil persilangan antara Siamese dan Burmese. Mereka memiliki karakteristik terbaik dari kedua ras ini: fisik yang atletis, kepintaran, dan sifat penyayang. Tonkinese sangat sosial, cerdas, dan vokal. Mereka sangat suka bermain dan biasanya sangat ramah terhadap orang asing, anak-anak, dan hewan peliharaan lain.',
    
    'Toyger': 'Toyger adalah ras yang dikembangkan untuk menyerupai harimau mini dengan pola garis-garis yang dramatis. Mereka memiliki tubuh yang atletis dan bulu pendek. Toyger sangat cerdas, mudah dilatih, dan ramah. Mereka sangat cocok untuk keluarga dan biasanya sangat baik dengan anak-anak dan hewan peliharaan lain.',
    
    'Turkish Angora': 'Turkish Angora berasal dari Turki dan memiliki sejarah panjang sebagai salah satu ras kucing tertua. Mereka memiliki bulu menengah hingga panjang yang halus dan tubuh yang ramping namun berotot. Turkish Angora sangat cerdas, lincah, dan suka bermain. Mereka sangat adaptif dan bisa menyesuaikan diri dengan berbagai lingkungan rumah tangga.',
    
    'Turkish Van': 'Turkish Van berasal dari wilayah Danau Van di Turki. Mereka memiliki bulu semi-panjang dengan pola warna khas pada kepala dan ekor sementara tubuh tetap putih. Uniknya, Turkish Van menyukai air dan sering disebut "kucing berenang". Mereka sangat cerdas, atletis, dan sangat energik. Turkish Van membutuhkan banyak ruang untuk bermain dan menjelajah.',
    
    'York Chocolate': 'York Chocolate adalah ras yang relatif baru dengan bulu panjang coklat solid atau coklat dengan campuran putih. Mereka memiliki temperamen yang sangat ramah, penyayang, dan suka bermain. York Chocolate sangat sosial dan biasanya sangat baik dengan anak-anak dan hewan peliharaan lain. Ras ini dikembangkan di New York pada tahun 1980-an.',
    
    'Unknown Cat Breed': 'Kucing ini tidak teridentifikasi sebagai salah satu ras spesifik yang dikenal model. Mungkin ini adalah kucing campuran (domestik), ras yang jarang, atau variasi yang tidak umum. Kucing campuran seringkali memiliki kesehatan yang baik karena keragaman genetik mereka dan dapat memiliki kombinasi sifat dari berbagai ras. Setiap kucing, terlepas dari rasnya, memiliki kepribadian unik dan layak mendapatkan kasih sayang dan perawatan yang baik.',
    'Bukan Kucing': 'Gambar yang Anda unggah kemungkinan besar bukan kucing. Mohon unggah gambar kucing untuk klasifikasi ras.' # Tambah info untuk "Bukan Kucing"
}

# Mapping indeks ke nama ras kucing
idx_to_class = {
    0: 'Abyssinian',
    1: 'American Bobtail',
    2: 'American Curl',
    3: 'American Shorthair',
    4: 'American Wirehair',
    5: 'Balinese',
    6: 'Bengal',
    7: 'Birman',
    8: 'Bombay',
    9: 'British Shorthair',
    10: 'Burmese',
    11: 'Burmilla',
    12: 'Chartreux',
    13: 'Cornish Rex',
    14: 'Devon Rex',
    15: 'Egyptian Mau',
    16: 'European Burmese',
    17: 'Exotic Shorthair',
    18: 'Havana Brown',
    19: 'Himalayan',
    20: 'Japanese Bobtail',
    21: 'Javanese',
    22: 'Korat',
    23: 'LaPerm',
    24: 'Maine Coon',
    25: 'Manx',
    26: 'Munchkin',
    27: 'Nebelung',
    28: 'Norwegian Forest Cat',
    29: 'Ocicat',
    30: 'Oriental',
    31: 'Persian',
    32: 'Pixiebob',
    33: 'Ragamuffin',
    34: 'Ragdoll',
    35: 'Russian Blue',
    36: 'Savannah',
    37: 'Scottish Fold',
    38: 'Selkirk Rex',
    39: 'Siamese',
    40: 'Siberian',
    41: 'Singapura',
    42: 'Snowshoe',
    43: 'Somali',
    44: 'Sphynx',
    45: 'Tonkinese',
    46: 'Toyger',
    47: 'Turkish Angora',
    48: 'Turkish Van',
    49: 'York Chocolate',
    50: 'Unknown Cat Breed' # Kelas yang ada saat ini
}

# MobileNetV2 model for cat breed classification
class MobileNetClassifier(nn.Module):
    def __init__(self, num_classes, pretrained=True, model_name='mobilenetv2_100'):
        super(MobileNetClassifier, self).__init__()
        self.model = timm.create_model(model_name, pretrained=pretrained, num_classes=num_classes)
        
    def forward(self, x):
        return self.model(x)

# Initialize device
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using device: {device}")

# Initialize model
num_classes = 51 # Jumlah kelas ras kucing (termasuk 'Unknown Cat Breed')
model = None

def load_model():
    global model
    try:
        # Initialize the model
        model = MobileNetClassifier(num_classes=num_classes, pretrained=False, model_name='mobilenetv2_100')
        
        # Get absolute path for model file
        model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'best_model_mobilenetv2_100_balanced.pth')
        print(f"Loading model from: {model_path}")
        
        # Verify model file exists
        if not os.path.exists(model_path):
            print(f"Error: Model file not found at {model_path}")
            return False
        
        # Add NumPy arrays to safe globals list (required for PyTorch 2.6+)
        torch.serialization.add_safe_globals(['numpy._core.multiarray.scalar'])
        
        try:
            # First try with weights_only=True (safer)
            checkpoint = torch.load(model_path, map_location=device, weights_only=True)
        except Exception as e:
            print(f"Could not load with weights_only=True: {e}")
            print("Trying with weights_only=False (less secure but more compatible)")
            # Fall back to weights_only=False (less secure but more compatible)
            checkpoint = torch.load(model_path, map_location=device, weights_only=False)
        
        # Print checkpoint keys for debugging
        print(f"Checkpoint keys: {checkpoint.keys() if isinstance(checkpoint, dict) else 'Not a dictionary'}")
        
        # If checkpoint contains state_dict directly
        if 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
        else:
            # If checkpoint is state_dict directly
            model.load_state_dict(checkpoint)
        
        model.to(device)
        model.eval()
        print("Model loaded successfully")
        return True
    except Exception as e:
        print(f"Error loading model: {e}")
        traceback.print_exc()
        return False

# Try to load the model at startup
model_loaded = load_model()

# Define transform for image preprocessing
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# Ambang batas kepercayaan untuk menentukan apakah gambar adalah kucing
CONFIDENCE_THRESHOLD_FOR_NON_CAT = 0.40

# Function to make predictions
def predict_cat_breed(image_path):
    start_time = time.time()
    
    try:
        # Open and preprocess image
        print(f"Loading image from {image_path}")
        image = Image.open(image_path).convert('RGB')
        
        # Display image info for debugging
        print(f"Image size: {image.size}, mode: {image.mode}")
        
        # Transform image
        image_tensor = transform(image).unsqueeze(0).to(device)
        
        # Check if model is available and loaded correctly
        global model, model_loaded
        
        # Try to reload model if not loaded
        if model is None or not model_loaded:
            print("Model not loaded, attempting to reload...")
            model_loaded = load_model()
        
        if model is not None and model_loaded:
            # Ensure model is in evaluation mode
            model.eval()
            
            # Make prediction
            with torch.no_grad():
                outputs = model(image_tensor)
                
                # Calculate probabilities with softmax
                probabilities = torch.nn.functional.softmax(outputs, dim=1)
                
                # Get prediction with highest value
                confidence, predicted_idx = torch.max(probabilities, 1)
                predicted_idx = predicted_idx.item()
                confidence_val = confidence.item()
                
                # Cek apakah indeks valid
                if predicted_idx in idx_to_class:
                    predicted_breed_name = idx_to_class[predicted_idx]
                    
                    # LOGIKA UTAMA: Cek Confidence Threshold
                    if confidence_val < CONFIDENCE_THRESHOLD_FOR_NON_CAT:
                        prediction = "Bukan Kucing"
                        prediction_info = breed_info.get("Bukan Kucing")
                        accuracy = round(confidence_val * 100, 2)
                        print(f"Predicted: Bukan Kucing (Confidence too low: {accuracy}%)")
                    else:
                        prediction = predicted_breed_name
                        prediction_info = breed_info.get(prediction, "Informasi tidak tersedia untuk ras ini.")
                        accuracy = round(confidence_val * 100, 2)
                        print(f"Predicted: {prediction}, Confidence: {accuracy}%")
                    
                    print(f"Top 3 predictions:")
                    # Get top 3 predictions for debugging
                    topk_values, topk_indices = torch.topk(probabilities, 3, dim=1)
                    topk_values = topk_values.squeeze().tolist()
                    topk_indices = topk_indices.squeeze().tolist()
                    
                    for i, (prob, idx) in enumerate(zip(topk_values, topk_indices)):
                        print(f"   {i+1}. {idx_to_class[idx]}: {prob*100:.2f}%")
                    
                    print(f"Prediction took {time.time() - start_time:.2f} seconds")
                    
                    return prediction, prediction_info, accuracy
                else:
                    print(f"Invalid prediction index: {predicted_idx}")
        
        # If we get here, something went wrong with the model prediction
        print("Warning: Using fallback prediction due to model issues")
        raise Exception("Model prediction failed")
            
    except Exception as e:
        print(f"Error in prediction function: {str(e)}")
        traceback.print_exc()
        
        # Return an error message
        return None, f"Error during prediction: {str(e)}", None

@app.route('/', methods=['GET', 'POST'])
def index():
    image_file = None
    prediction = None
    prediction_info = None
    accuracy = None
    error_msg = None
    
    if request.method == 'POST':
        # Check if file exists
        if 'file' not in request.files:
            error_msg = "File tidak ditemukan"
            return render_template('index.html', error=error_msg)
        
        file = request.files['file']
        
        # Check if filename is empty
        if file.filename == '':
            error_msg = "Tidak ada file yang dipilih"
            return render_template('index.html', error=error_msg)
        
        if file:
            try:
                # Add timestamp to filename to prevent cache
                timestamp = int(time.time())
                filename = f"{timestamp}_{secure_filename(file.filename)}"
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                
                image_file = filename
                
                # Make prediction
                prediction, prediction_info, accuracy = predict_cat_breed(file_path)
                
                # Check if prediction was successful (not None)
                if prediction is None:
                    error_msg = prediction_info  # Use error message from prediction function
                    prediction_info = None
                    accuracy = None
                
                # Clean up old files
                cleanup_old_files()
                
            except Exception as e:
                error_msg = f"Error saat memproses gambar: {str(e)}"
                print(f"Error in route: {str(e)}")
                traceback.print_exc()
    
    # Add anti-cache parameter to ensure browser does not cache
    anti_cache = int(time.time())
    
    return render_template('index.html', 
                           image_file=image_file,
                           prediction=prediction,
                           prediction_info=prediction_info,
                           accuracy=accuracy,
                           error=error_msg,
                           anti_cache=anti_cache)

def cleanup_old_files():
    """Delete old files in uploads folder (keep 10 most recent)"""
    try:
        files = [os.path.join(app.config['UPLOAD_FOLDER'], f) for f in os.listdir(app.config['UPLOAD_FOLDER']) 
                 if os.path.isfile(os.path.join(app.config['UPLOAD_FOLDER'], f))]
        
        # Sort by modification time
        files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        
        # Delete old files (keep 10 most recent)
        for old_file in files[10:]:
            os.remove(old_file)
    except Exception as e:
        print(f"Error during cleanup: {str(e)}")

if __name__ == '__main__':
    # Run Flask app
    app.run(debug=True, port=5001)