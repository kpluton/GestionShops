#!/bin/bash

# clear
echo "🧹 Nettoyage des fichiers de cache Python..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true


if [ ! -d "apps" ]; then
    echo "❌ Le répertoire 'apps' n'existe pas. Assurez-vous d'être à la racine de votre projet."
else
  for app_path in apps/*; do
    # On vérifie que c'est bien un répertoire avant de continuer
    if [ -d "" ]; then
        # On extrait le nom de l'application à partir du chemin complet
        app=

        # On vérifie que le répertoire de tests existe
        if [ -d "/tests" ]; then
            echo "Traitement de ..."

            # Utilisation d'une boucle pour éviter la répétition
            for test_type in models serializers views permissions roles; do
                source_file="apps//tests/test_.py"

                # Correction de l'erreur ici pour le nom de fichier de destination
                dest_file="apps//tests/test__.py"

                if [ -f "" ]; then
                    mv "" ""
                    echo "  ✅ Renommé  en "
                fi
            done
        fi
    fi
  done
fi
rm -rf test_media

echo ""
echo ""
echo "✅ Nettoyage terminé!"
echo ""
echo ""
