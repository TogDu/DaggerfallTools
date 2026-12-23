from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.Qt3DCore import *

from PyQt5.Qt3DExtras import QDiffuseSpecularMaterial, QSphereMesh


class QDaggerLight():
    def __init__(self, obj):
        self.obj = obj

    def toNodes(self, rdb, scene):
        node = QEntity(scene)
        pos = self.obj["position"]

        nodeTransform = QTransform()
        nodeTransform.setTranslation(QVector3D(pos["X"], -pos["Y"], pos["Z"]))

        mesh = QSphereMesh()
        mesh.setRadius(10)

        material = QDiffuseSpecularMaterial(scene )
        material.setAmbient(QColor(0, 0, 240, 255))
        material.setDiffuse(QColor(0, 0, 240, 255))

        node.addComponent(mesh)	
        node.addComponent(nodeTransform)		
        node.addComponent(material)	

        self.nodes = [node]
        self.materials = [material]
        
        return [node]