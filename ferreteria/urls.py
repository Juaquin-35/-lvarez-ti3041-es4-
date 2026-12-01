from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Landing Page / Catálogo
    path('', views.home, name='home'),
    
    # Autenticación
    path('registro/', views.registro, name='registro'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Carrito de Compras
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/eliminar/<int:producto_id>/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('carrito/procesar/', views.procesar_compra, name='procesar_compra'),

    # Administración CRUD en la web
    path('sitio/producto/nuevo/', views.producto_crear_web, name='producto_crear_web'),
    path('sitio/producto/editar/<int:pk>/', views.producto_editar_web, name='producto_editar_web'),
    path('sitio/producto/eliminar/<int:pk>/', views.producto_eliminar_web, name='producto_eliminar_web'),
    path('sitio/panel/', views.panel_administracion, name='panel_administracion'),

    # Reportes
    path('reportes/agrupacion/', views.reporte_agrupacion, name='reporte_agrupacion'),
    path('reportes/umbral/', views.reporte_umbral, name='reporte_umbral'),

    path('contacto/', views.contacto_view, name='contacto'),

    path('sitio/consultas/', views.lista_consultas_web, name='lista_consultas'),
]