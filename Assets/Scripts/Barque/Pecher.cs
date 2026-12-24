using System.Collections;
using System.Collections.Generic;
using Unity.XR.CoreUtils;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;
using UnityEngine.XR.Interaction.Toolkit.Interactors;
using TMPro;
public class Pecher : MonoBehaviour
{
    [Header("Reglage peche")]
    [SerializeField] private float TminPeche = 3f;
    [SerializeField] private float TMaxPeche = 6f;
    [SerializeField] private int cptrPrises=0;
    [SerializeField] private GameObject Recolte;
    [SerializeField] private GameObject Hamecon;
    private enum Etat { Repos, LigneLancee, CaMord }
    private Etat etat = Etat.Repos;
    private int appats = 4; // nombres d'appats

    [Header("Element Canne")]
    [SerializeField] private XRGrabInteractable canne;
    [SerializeField] private GameObject[] prises;
    [SerializeField] private FilDePeche fil;
    [Header("Position canne")]
    [SerializeField] private Vector3 placeCanne;
    [SerializeField] private Quaternion rotationCanne;
    private bool finPeche = false;
    [Header("Text Ardoise")]
    [SerializeField] private TMP_Text ardoise;
    public void MajArdoise()
    {
        if (appats == 0)
        {
            ardoise.text = "\n<size=150%>Plus d'appâts !" + "\n<size=75%>\nPour partir :\nmoteur à l'arrière";
        }
        else
        {
            ardoise.text = "\n<size=200%>Appâts : " + appats + "\n<size=75%>\nPour partir :\nmoteur à l'arrière";
        }
        
    }

    public void AppuiGachette()
    {
        switch (etat)
        {
            case Etat.Repos: 
                if(appats>0 && finPeche==false){
                    if (Recolte!=null && Recolte.transform.parent == Hamecon.transform)
                    {
                        Debug.Log("decorcher la prise");
                        ardoise.text = "\n<size=150%>Décroche\nta prise !";
                        //animation future / retour visuel pour le joueurs
                    }
                    else
                    {
                        Lancer();
                    }

                }else{
                    if (appats <= 0)
                    {
                        Debug.Log("Plus d'appats");
                    }
                    if (finPeche == true)
                    {
                        Debug.Log("Vous ne pouvez plus pecher pour le moment");
                    }
                }
                break;
            case Etat.LigneLancee:
                break;
            case Etat.CaMord:
                Ferrer();
                break;

        }
    }

    public void Reposer()
    {
        transform.localPosition=placeCanne;
        transform.localRotation=rotationCanne;
    }
    private void Lancer()
    {
        appats--;
        MajArdoise();
        etat = Etat.LigneLancee;
        Debug.Log("ligne lancée !");
        Invoke("Mordre",Random.Range(TminPeche, TMaxPeche));
        fil.Lancer();
    }

    private void Mordre()
    {
        etat = Etat.CaMord;
        fil.Mordre();
        Debug.Log("Ca Mord !");
        var main = canne.firstInteractorSelecting as XRBaseInputInteractor;
        if (main != null) main.SendHapticImpulse(0.7f, 0.5f);
        
    }
    private void Ferrer()
    {
        etat = Etat.Repos;
        Debug.Log("Attrapé !");
        Recolte = Instantiate(prises[cptrPrises], Hamecon.transform.position, Quaternion.identity, Hamecon.transform);
        cptrPrises = (cptrPrises+1)%prises.Length;
        fil.Remonter();
    }
    public void RangerLigne(){
        CancelInvoke("Mordre");
        etat=Etat.Repos;
        finPeche= true;
        fil.Remonter();
    }
    
    // Start is called before the first frame update
    void Start()
    {
        appats = prises.Length;
        placeCanne = transform.localPosition;
        rotationCanne = transform.localRotation;
        ardoise.fontMaterial.renderQueue = 2005;
        MajArdoise();
    }

    // Update is called once per frame
    void Update()
    {
        
    }
}
