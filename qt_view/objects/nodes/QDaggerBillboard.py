from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.Qt3DCore import *

from PyQt5.Qt3DRender import QTextureLoader
from PyQt5.Qt3DExtras import QTextureMaterial, QCuboidMesh

from dagger import Texture

class QDaggerBillboard():
    def __init__(self, obj):
        self.obj = obj


    def getMarker(self, x=20, y=20):
        obj = QCuboidMesh()
        obj.setXExtent(x)
        obj.setYExtent(y)
        obj.setZExtent(0)
        return obj
    
    def toNodes(self, rdb, scene):
        node = QEntity(scene)
        pos = self.obj["position"]

        nodeTransform = QTransform()
        nodeTransform.setTranslation(QVector3D(pos["X"], -pos["Y"], pos["Z"]))

        # flat marker
        path = Texture.GetPath(self.obj['data']['findex'], self.obj['data']['type'])
        with open(path, 'rb') as img:
            x, y = Texture.GetTextureSize(self.obj['data']['findex'], self.obj['data']['type'])
            mesh = self.getMarker(x,y)
            
            material = QTextureMaterial( scene )
            texture = QTextureLoader(mesh)
            texture.setSource(QUrl().fromLocalFile(path))
            material.setTexture(texture)
            # material.setAlphaBlendingEnabled(True)

        node.addComponent(mesh)	
        node.addComponent(nodeTransform)		
        node.addComponent(material)	

        self.nodes = [node]
        self.materials = [material]

        return [node]