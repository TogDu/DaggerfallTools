from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.Qt3DCore import *

from PyQt5.Qt3DRender import QCamera, QCameraLens, QRenderAspect , QGeometryRenderer, QGeometry, QBuffer, QAttribute, QTextureLoader
from PyQt5.Qt3DInput import QInputAspect
from PyQt5.Qt3DExtras import QForwardRenderer, QDiffuseSpecularMaterial, QTextureMaterial , Qt3DWindow, QFirstPersonCameraController , QCuboidMesh , QSphereMesh


import math
import struct

from dagger import Mesh, Utils, Consts, Texture
from . import RDBTreeWidget
from .objects import lineObject, meshObject, QDaggerNode

class RsrcCache():
	def __init__(self, scene):
		self.colors = dict()
		self.meshs_full = dict()
		self.meshs_wire = dict()

		self.scene = scene
		self.init_colors()

	def init_colors(self):
		c = QDiffuseSpecularMaterial(self.scene )
		c.setAmbient(QColor(0,0,0, 255))
		c.setDiffuse(QColor(0,0,0, 255))
		self.colors['black'] = c

		c = QDiffuseSpecularMaterial(self.scene )
		c.setAmbient(QColor(255,0,0, 255))
		c.setDiffuse(QColor(255,0,0, 255))
		self.colors['wire_selected'] = c

		c = QDiffuseSpecularMaterial(self.scene )
		c.setAmbient(QColor(0,240,0, 255))
		c.setDiffuse(QColor(0,240,0, 255))
		self.colors['mesh_door'] = c

		c = QDiffuseSpecularMaterial(self.scene )
		c.setAmbient(QColor(240, 0, 0, 255))
		c.setDiffuse(QColor(240, 0, 0, 255))
		self.colors['mesh_act'] = c
		
		c = QDiffuseSpecularMaterial(self.scene )
		c.setAmbient(QColor(240, 240, 240, 255))
		c.setDiffuse(QColor(240, 240, 240, 255))
		self.colors['mesh_default'] = c

		c = QDiffuseSpecularMaterial(self.scene )
		c.setAmbient(QColor(0, 0, 240, 255))
		c.setDiffuse(QColor(0, 0, 240, 255))
		self.colors['light'] = c

class DaggerMainView(QWidget):
	def __init__(self, rdb, dbg_wire, dbg_normals):
		super().__init__()
		self.rdb = rdb
		self.dbg_wire = dbg_wire
		self.dbg_normals = dbg_normals
		
		self.view = Qt3DWindow()
		self.container = self.createWindowContainer(self.view)

		vboxlayout = QHBoxLayout()
		self.treeView = RDBTreeWidget.RDBTreeWidget(self, rdb)
		self.treeView.setFixedWidth(300)
		vboxlayout.addWidget(self.treeView)
		
		vboxlayout.addWidget(self.container)
		self.setLayout(vboxlayout)

		self.wireDict = dict()

		self.scene = QEntity()

		self.cache = RsrcCache(self.scene)
		self.createScene()

		# Camera.
		self.initialiseCamera(self.view)
		
		self.view.defaultFrameGraph().setClearColor(QColor(50,50,50))
		self.view.setRootEntity(self.scene)


		
	def changeHighlight(self):

		if self.treeView.highlightedID not in self.wireDict:
			return 
		
		new_sel = self.wireDict[self.treeView.highlightedID]["node"]
		new_mat = self.wireDict[self.treeView.highlightedID]["mat"]

		new_sel.removeComponent(new_mat)
		new_sel.addComponent(self.cache.colors["wire_selected"])	

		self.wireDict[self.treeView.highlightedID]["mat"] = self.cache.colors["wire_selected"]

		if self.treeView.highlightedID_prev != -1:
				old_sel = self.wireDict[self.treeView.highlightedID_prev]["node"]
				old_mat = self.wireDict[self.treeView.highlightedID_prev]["mat"]

				old_sel.removeComponent(old_mat)
				old_sel.addComponent(self.cache.colors["black"])	

				self.wireDict[self.treeView.highlightedID_prev]["mat"] = self.cache.colors["black"]

		self.treeView.highlightedID_prev = self.treeView.highlightedID

		
	def initialiseCamera(self, view):
		# Camera.
		self.camera = view.camera()
		self.camera.lens().setPerspectiveProjection(45.0, 16.0 / 9.0, 0.1, 1000000.0)
		self.camera.setPosition(QVector3D(100,100,100))
		self.camera.setViewCenter(QVector3D(0.0, 0.0, 0.0))

		# For camera controls.
		camController = QFirstPersonCameraController(self.scene)
		camController.setLinearSpeed(500.0)
		camController.setLookSpeed(300.0)
		camController.setCamera(self.camera)
	
	def findObjByID(self, id):
		for row in self.rdb["objRoot"]:
			for col in row:
				if col == None:
					continue
				for obj in col:
					if obj["id"] == id:
						return obj
		return None

		
	def createScene(self):
		for row in self.rdb["objRoot"]:
			for col in row:
				if col == None:
					continue
				for obj in col:
					if obj["type"] == Consts.BILLBOARD_TYPE:
						continue

					dag_obj = QDaggerNode.QDaggerNode(self.rdb, obj)
					nodes = dag_obj.addToScene(self.scene)

					if self.dbg_wire and obj["type"] == Consts.MODEL_TYPE:
						dag_obj = QDaggerNode.QDaggerNode(self.rdb, obj, Consts.DBG_WIRE_TYPE)
						handler = dag_obj.addToScene(self.scene)
						self.wireDict[ obj['id'] ] = { "mat":handler.materials[0], "node":handler.nodes[0] }
					
		#bilboard should be rendered after solids to avoid alpha blending oddities
		for row in self.rdb["objRoot"]:
			for col in row:
				if col == None:
					continue
				for obj in col:
					if obj['type'] == 3:
						dag_obj = QDaggerNode.QDaggerNode(self.rdb, obj)
						nodes = dag_obj.addToScene(self.scene)

					else:
						continue


		return 
