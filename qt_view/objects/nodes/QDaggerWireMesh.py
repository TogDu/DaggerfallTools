from PyQt5.QtGui import QVector3D, QColor
from PyQt5.Qt3DCore import *

from PyQt5.Qt3DRender import  QGeometryRenderer, QGeometry, QBuffer, QAttribute
from PyQt5.Qt3DExtras import  QDiffuseSpecularMaterial

from dagger import Consts, Mesh

import struct

class QDaggerWireMesh():
    def __init__(self, obj):
        self.obj = obj

    def __ParseDaggerModel(self, id):
        with open(Consts.MODEL_PATH+'%s.3d'%id, 'rb') as f:
            m = Mesh.Mesh()
            m.Parse(f)
            m.CalculatePointsNormal()
            
            obj = QGeometryRenderer()
            customGeo = QGeometry(obj)
            verticesBuffer = QBuffer(QBuffer.VertexBuffer, customGeo)
            idxBuffer = QBuffer(QBuffer.IndexBuffer, customGeo)
            
            vertices = b""
            for i in range(m.header.pointCount):
                p = m.points[i]
                vertices += struct.pack('3f', p.X/0x100, -p.Y/0x100, p.Z/0x100)
            verticesBuffer.setData(vertices)	
        
            
            idx = b""
            for i in range(m.header.planeCount):
                p = m.planes[i]
                for k in range(1, p.pointCount-1):
                    idx += struct.pack('2H', p.points[0].id, p.points[k].id)
                    idx += struct.pack('2H', p.points[k].id, p.points[k+1].id)
                    idx += struct.pack('2H', p.points[k+1].id, p.points[0].id)
            idxBuffer.setData(idx)
            
            positions = QAttribute()
            positions.setAttributeType(QAttribute.VertexAttribute)
            positions.setBuffer(verticesBuffer)
            positions.setDataType(QAttribute.Float)
            positions.setDataSize(3)
            positions.setByteOffset(0)
            positions.setByteStride(0)
            positions.setCount(m.header.pointCount)
            positions.setName(QAttribute.defaultPositionAttributeName())
            
            index = QAttribute()
            index.setAttributeType(QAttribute.IndexAttribute)
            index.setBuffer(idxBuffer)
            index.setDataType(QAttribute.UnsignedShort)
            index.setDataSize(1)
            index.setByteOffset(0)
            index.setByteStride(0)
            index.setCount(int(len(idx)/2))
            
            customGeo.addAttribute(positions)
            customGeo.addAttribute(index)
            
            obj.setPrimitiveType(QGeometryRenderer.Lines)
            obj.setInstanceCount(1)
            
            obj.setGeometry(customGeo)
            return obj	
    
    def toNodes(self, rdb, scene):
        node = QEntity(scene)
        pos = self.obj["position"]

        nodeTransform = QTransform()
        nodeTransform.setTranslation(QVector3D(pos["X"], -pos["Y"], pos["Z"]))

        model = rdb["modelsRef"][self.obj["data"]["modelID"]]
        modelID = int(model['type']+model['id'])
        
        rot = self.obj["data"]["rotation"]
        nodeTransform.setRotationX( (rot["X"]/512)*90)
        nodeTransform.setRotationY( -(rot["Y"]/512)*90)
        nodeTransform.setRotationZ( (rot["Z"]/512)*90)

        material = QDiffuseSpecularMaterial(scene )
        material.setAmbient(QColor(0, 0, 0, 255))
        material.setDiffuse(QColor(0, 0, 0, 255))

        mesh =  self.__ParseDaggerModel(modelID)

        node.addComponent(nodeTransform)		
        node.addComponent(material)		

        node.addComponent(mesh)	
        node.addComponent(nodeTransform)		
        node.addComponent(material)	

        self.nodes = [node]
        self.materials = [material]

        return [node]