from database import db
from datetime import datetime

class Wilayah(db.Model):
    __tablename__ = 'wilayah'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nama_kabupaten = db.Column(db.String(100), nullable=False)
    pou = db.Column(db.Float, nullable=False)
    produksi_padi = db.Column(db.Float, nullable=False)
    stunting = db.Column(db.Float, nullable=False)
    pengeluaran_makanan = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    cluster_result = db.relationship('ClusterResult', backref='wilayah', uselist=False, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'nama_kabupaten': self.nama_kabupaten,
            'pou': self.pou,
            'produksi_padi': self.produksi_padi,
            'stunting': self.stunting,
            'pengeluaran_makanan': self.pengeluaran_makanan,
        }

class ClusterResult(db.Model):
    __tablename__ = 'cluster_result'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    wilayah_id = db.Column(db.Integer, db.ForeignKey('wilayah.id'), nullable=False)
    cluster_label = db.Column(db.Integer, nullable=False)
    kategori = db.Column(db.String(30), nullable=False)
    pca_x = db.Column(db.Float)
    pca_y = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'wilayah_id': self.wilayah_id,
            'cluster_label': self.cluster_label,
            'kategori': self.kategori,
            'pca_x': self.pca_x,
            'pca_y': self.pca_y,
        }

class ClusterConfig(db.Model):
    __tablename__ = 'cluster_config'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    k_value = db.Column(db.Integer, nullable=False)
    silhouette_score = db.Column(db.Float)
    inertia = db.Column(db.Float)
    is_selected = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
