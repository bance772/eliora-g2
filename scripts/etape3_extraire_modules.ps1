# =============================================================================
#  ÉLIORA - G2 - Étape 3 : extraction des modules ENVO et NCBI Taxonomy avec ROBOT
#
#  L'énoncé demande d'extraire un module des grosses ontologies de domaine
#  plutôt que de tout importer.
#    - ENVO          : méthode SLME (BOT) -> le module garde les super-classes,
#                      utile pour les requêtes sur la hiérarchie (QC5).
#    - NCBI Taxonomy : méthode MIREOT sur « taxslim », sous-ensemble allégé
#                      (l'ontologie complète pèse plusieurs Go).
#
#  Prérequis : Java 11+ et ROBOT (https://robot.obolibrary.org) dans le PATH.
#  Utilisation, depuis la racine du dépôt :
#      powershell -ExecutionPolicy Bypass -File scripts\etape3_extraire_modules.ps1
#
#  Les listes de termes (ontology/modules/*_termes.txt) se remplissent avec les
#  identifiants trouvés à l'étape 2 (test de couverture) puis à l'étape 5.
# =============================================================================

$ErrorActionPreference = "Stop"
$modules = "ontology\modules"
$cache = "$modules\sources"
New-Item -ItemType Directory -Force -Path $cache | Out-Null

# 1. Téléchargement des ontologies sources (non versionnées : voir .gitignore)
if (-not (Test-Path "$cache\envo.owl")) {
    Invoke-WebRequest "http://purl.obolibrary.org/obo/envo.owl" -OutFile "$cache\envo.owl"
}
if (-not (Test-Path "$cache\taxslim.owl")) {
    Invoke-WebRequest "http://purl.obolibrary.org/obo/ncbitaxon/subsets/taxslim.owl" -OutFile "$cache\taxslim.owl"
}

# 2. Module ENVO (SLME / BOT)
$termesEnvo = Get-Content "$modules\envo_termes.txt" | Where-Object { $_ -match "^http" }
if ($termesEnvo.Count -eq 0) { Write-Warning "envo_termes.txt est vide : module ENVO ignoré." } else {
robot extract --method BOT `
    --input "$cache\envo.owl" `
    --term-file "$modules\envo_termes.txt" `
    annotate --ontology-iri "https://eliora.ujkz.bf/ontology/g2/modules/envo" `
             --annotation rdfs:comment "Module ENVO extrait par ROBOT (BOT) pour ELIORA G2" `
    --output "$modules\envo_g2.owl"
}

# 3. Module NCBI Taxonomy (MIREOT, jusqu'au domaine Eukaryota)
robot extract --method MIREOT `
    --input "$cache\taxslim.owl" `
    --lower-terms "$modules\ncbitaxon_termes.txt" `
    --upper-term "http://purl.obolibrary.org/obo/NCBITaxon_2759" `
    annotate --ontology-iri "https://eliora.ujkz.bf/ontology/g2/modules/ncbitaxon" `
             --annotation rdfs:comment "Module NCBITaxon extrait par ROBOT (MIREOT) pour ELIORA G2" `
    --output "$modules\ncbitaxon_g2.owl"

Write-Host "Modules écrits dans $modules : envo_g2.owl, ncbitaxon_g2.owl"
Write-Host "Ajoutez-les à l'ontologie dans Protégé : Active ontology > Imported ontologies > Import an ontology contained in a local file."
