from PyQt5.QtGui import QVector3D, QColor
from PyQt5.QtCore import QUrl
from PyQt5.Qt3DCore import *

from PyQt5.Qt3DRender import QTextureLoader, QGeometryRenderer, QGeometry, QBuffer, QAttribute
from PyQt5.Qt3DExtras import QTextureMaterial, QSphereMesh, QDiffuseSpecularMaterial

from dagger import Texture, Mesh, Consts

import struct

	
class QDaggerMesh():
    def __init__(self, obj):
        self.obj = obj

    def __parseDaggerModel(self, id):
        with open(Consts.MODEL_PATH+'%s.3d'%id, 'rb') as f:
            m = Mesh.Mesh()
            m.Parse(f)
            m.CalculatePointsNormal()

            objects = []
            texture_ids = []
            for i in range(m.header.planeCount):
                p = m.planes[i]
                if p.texture not in texture_ids:
                    texture_ids.append(p.texture)

            for sub_id in texture_ids:
                t_x, t_y = Texture.GetTextureSize( sub_id>>7, sub_id&0x7F)
                #The units of Daggerfall UV texture coordinates are absolute, in subpixel resolution. Every 16 units of UV represents 1 pixel of texture width/height.
                t_x *= 0x10
                t_y *= 0x10

                obj = QGeometryRenderer()

                customGeo = QGeometry(obj)
                verticesBuffer = QBuffer(QBuffer.VertexBuffer, customGeo)
                textCoordsBuffer = QBuffer(QBuffer.VertexBuffer, customGeo)
                normalsBuffer = QBuffer(QBuffer.VertexBuffer, customGeo)
                idxBuffer = QBuffer(QBuffer.IndexBuffer, customGeo)
                
                idx = b""
                text = b""

                vertices = b""
                normalsBuff = b""

                triangleCount = 0
                pointsCount   = 0

                for i in range(len(m.planes)):
                    p = m.planes[i]

                    if p.texture != sub_id:
                        continue

                    P0 = m.points[p.points[0].id]
                    n0 = m.pointNormals[p.points[0].id]
                    P1 = m.points[p.points[1].id]
                    P2 = m.points[p.points[2].id]

                    #Yet another odditie: texture coordinates for are expressed as a delta to PO, same for P2 to P1
                    uv_0 = [p.points[0].u, p.points[0].v]
                    uv_1 = [uv_0[0] + p.points[1].u, uv_0[1] + p.points[1].v]
                    uv_2 = [uv_1[0] + p.points[2].u, uv_1[1] + p.points[2].v]

                    uv_list = [uv_0, uv_1, uv_2]

                    if p.pointCount > 3:
                        unkPoints = []
                        for k in range(3, p.pointCount):
                            unkPoints.append([m.points[p.points[k].id].X,
                                              m.points[p.points[k].id].Y,
                                              m.points[p.points[k].id].Z
                                            ])
                            
                        #Daggerfall models only includes coordinates for first three points of a plane
                        # => other points u,v coordinates must be recovered trough planar projection
                        rec_uv = Texture.planarPointsProjection(
                            unkPoints,
                            [P0.X, P0.Y, P0.Z],
                            [P1.X, P1.Y, P1.Z],
                            [P2.X, P2.Y, P2.Z],
                            uv_0, uv_1, uv_2
                            )

                        for r in rec_uv:
                            uv_list.append( [int(r[0]), int(r[1])])

                    #Split a plane (are they all convex?) into a triangle span
                    for k in range(1, p.pointCount-1):
                        
                        #draw "internal facing" triangles
                        # => so 0 -> k+1 -> k

                        # add points to buffer (as a point can have mutliple texture coordinates, we need to duplicate them)
                        Pk = m.points[p.points[k].id]
                        nK = m.pointNormals[p.points[k].id]
                        Pk1 = m.points[p.points[k+1].id]
                        nK1 = m.pointNormals[p.points[k].id]

                        vertices += struct.pack('3f', P0.X/0x100, -P0.Y/0x100, P0.Z/0x100)
                        vertices += struct.pack('3f', Pk1.X/0x100, -Pk1.Y/0x100, Pk1.Z/0x100)
                        vertices += struct.pack('3f', Pk.X/0x100, -Pk.Y/0x100, Pk.Z/0x100)

                        normalsBuff += struct.pack('3f', n0.X, -n0.Y, n0.Z)
                        normalsBuff += struct.pack('3f', nK1.X, -nK1.Y, nK1.Z)
                        normalsBuff += struct.pack('3f', nK.X, -nK.Y, nK.Z)

                        #add texture coordinates :
                        u_0, v_0 = uv_list[0]
                        u_1, v_1 = uv_list[k]
                        u_2, v_2 = uv_list[k+1]

                        text += struct.pack('2f', u_0/t_x,v_0/t_y)
                        text += struct.pack('2f', u_2/t_x,v_2/t_y)
                        text += struct.pack('2f', u_1/t_x,v_1/t_y)
                        
                        #add Indexes
                        idx += struct.pack('3H', pointsCount, pointsCount+1, pointsCount+2)

                        pointsCount += 3
                        triangleCount += 1

                verticesBuffer.setData(vertices)
                idxBuffer.setData(idx)
                normalsBuffer.setData(normalsBuff)	
                textCoordsBuffer.setData(text)
                
                positions = QAttribute()
                positions.setAttributeType(QAttribute.VertexAttribute)
                positions.setBuffer(verticesBuffer)
                positions.setVertexBaseType(QAttribute.Float)
                positions.setVertexSize(3)
                positions.setCount(pointsCount)
                positions.setName(QAttribute.defaultPositionAttributeName())
                
                normals = QAttribute()
                normals.setAttributeType(QAttribute.VertexAttribute)
                normals.setBuffer(normalsBuffer)
                normals.setVertexBaseType(QAttribute.Float)
                normals.setVertexSize(3)
                normals.setCount(pointsCount)
                normals.setName(QAttribute.defaultNormalAttributeName())
                
                index = QAttribute()
                index.setAttributeType(QAttribute.IndexAttribute)
                index.setBuffer(idxBuffer)
                index.setVertexBaseType(QAttribute.UnsignedShort)
                index.setVertexSize(1)
                index.setCount(pointsCount)

                textures = QAttribute()
                textures.setAttributeType(QAttribute.VertexAttribute)
                textures.setBuffer(textCoordsBuffer)
                textures.setVertexBaseType(QAttribute.Float)
                textures.setVertexSize(2)
                textures.setName(QAttribute.defaultTextureCoordinateAttributeName())
                
                customGeo.addAttribute(positions)
                customGeo.addAttribute(normals)
                customGeo.addAttribute(index)
                customGeo.addAttribute(textures)
                
                obj.setPrimitiveType(QGeometryRenderer.Triangles)
                obj.setInstanceCount(1)
                
                obj.setGeometry(customGeo)
                objects.append(obj)
                
            return objects, texture_ids

    def doorMarker(self, scene):
        node = QEntity(scene)
        pos = self.obj["position"]

        nodeTransform = QTransform()
        nodeTransform.setTranslation(QVector3D(pos["X"], -pos["Y"], pos["Z"]))

        mesh = QSphereMesh()
        mesh.setRadius(10)

        material = QDiffuseSpecularMaterial(scene )
        material.setAmbient(QColor(0, 240, 0, 255))
        material.setDiffuse(QColor(0, 240, 0, 255))

        node.addComponent(mesh)	
        node.addComponent(nodeTransform)		
        node.addComponent(material)	

        self.nodes = [node]
        self.materials = [material]
        
        return node

    def actMarker(self, scene):
        node = QEntity(scene)
        pos = self.obj["position"]

        nodeTransform = QTransform()
        nodeTransform.setTranslation(QVector3D(pos["X"], -pos["Y"], pos["Z"]))

        mesh = QSphereMesh()
        mesh.setRadius(10)

        material = QDiffuseSpecularMaterial(scene )
        material.setAmbient(QColor(240, 0, 0, 255))
        material.setDiffuse(QColor(240, 0, 0, 255))

        node.addComponent(mesh)	
        node.addComponent(nodeTransform)		
        node.addComponent(material)	

        self.nodes = [node]
        self.materials = [material]
        
        return node
    
    def toNodes(self,  rdb, scene):
        model = rdb["modelsRef"][self.obj["data"]["modelID"]]
        modelID = int(model['type']+model['id'])
    
        meshs_list, textures_list = self.__parseDaggerModel(modelID)

        self.nodes = []
        self.materials = []

        if "action" in self.obj["data"]:
            self.nodes.append(self.actMarker(scene))

        if int(model['type']) == Consts.MODEL_TYPE_DOOR:
            self.nodes.append(self.doorMarker(scene))

        for i in range(len(meshs_list)):
            mesh = meshs_list[i]

            node = QEntity(scene)
            pos = self.obj["position"]

            nodeTransform = QTransform()
            nodeTransform.setTranslation(QVector3D(pos["X"], -pos["Y"], pos["Z"]))

            rot = self.obj["data"]["rotation"]
            nodeTransform.setRotationX( (rot["X"]/512)*90)
            nodeTransform.setRotationY( -(rot["Y"]/512)*90)
            nodeTransform.setRotationZ( (rot["Z"]/512)*90)


            t_findex = textures_list[i] >> 7
            t_type = textures_list[i]&0x7F
            path = Texture.GetPath(t_findex, t_type)
            with open(path, 'rb') as img:
                material = QTextureMaterial(scene )
                texture = QTextureLoader(mesh)
                texture.setMirrored(False)
                texture.setSource(QUrl().fromLocalFile(path))
                material.setTexture(texture)
                # material.setAlphaBlendingEnabled(True)


            node.addComponent(mesh)	
            node.addComponent(nodeTransform)		
            node.addComponent(material)	

            self.nodes.append(node)
            self.materials.append(material)

        return [node]