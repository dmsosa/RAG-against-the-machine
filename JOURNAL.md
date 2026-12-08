*Bonjour, je m'appelle Durian, et je vois aiderai a bien faire le R.A.G, de rien!*

# Chapitre Une:

Mon information, mes donnees, tout ca qu'il modele sait, d'ou il vien? -> de notre fichiers, les fichiers txt, .py, .md, donc, j'ai besoin de cache tout ces fichiers dans une depot. Qui si appelle /data/raw

Aussi, qui est l'objectif du process d'indexation? par exemple, comment je sais qui j'ai construit une index correcte, quelle ist la condition pour savoir qui cést une index bon.

# Chapitre Deux:

Comprendre bien le estrategie du Chunker qui Langchaing utilise.

Comment LangChain utilise tiktokenizer, et combien?

Porquoi pour le CharacterSplitter LangChain utilise l'estrategie du faire une split et apres faire une merge, et
pas simplement faire une chunk de taille fixed?

Qu'est ce que _create_docs fait?
	Une Doc, c'est une MinimalSource our Chunk class dans ce projet, qui contient le content du file et aussi metadata

Pour LangChain, une chunk est simplement du text, mais comment
creent elles les documents a partir d'une file?


Porquoi le LangChain utilise une fonction abstract?
	Pour implementer le meme logique de recursiveSplitter avec
	separateurs differents, on fonction du langage (.py, .pdf, etc...)

Porquoi le LangChain utilise l'estrategie du split par regexp?
	R>: lorsque selon le langage, les separateurs peut etret signalises comment une pattern regexp