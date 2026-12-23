using System.Collections;
using System.Collections.Generic;
using Unity.XR.CoreUtils;
using UnityEngine;

public class Pecher : MonoBehaviour
{

    [SerializeField] private float TminPeche = 3f;
    [SerializeField] private float TMaxPeche = 6f;
    private enum Etat { Repos, LigneLancee, CaMord }
    private Etat etat = Etat.Repos;


    [SerializeField] private GameObject[] prises;
    private int appats = 4; // nombres d'appats
    [SerializeField] private int cptrPrises=0;
    [SerializeField] private GameObject Recolte;
    [SerializeField] private GameObject Hamecon;

    [SerializeField] private FilDePeche fil;
    private bool finPeche = false;
    public void RangerLigne(){
        CancelInvoke("Mordre");
        etat=Etat.Repos;
        finPeche= true;
        fil.Remonter();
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

    private void Lancer()
    {
        appats--;
        etat = Etat.LigneLancee;
        Debug.Log("ligne lancée !");
        Invoke("Mordre",Random.Range(TminPeche, TMaxPeche));
        fil.Lancer();
    }

    private void Mordre()
    {
        etat = Etat.CaMord;
        Debug.Log("Ca Mord !");
        
    }
    private void Ferrer()
    {
        etat = Etat.Repos;
        Debug.Log("Attrapé !");
        Recolte = Instantiate(prises[cptrPrises], Hamecon.transform.position, Quaternion.identity, Hamecon.transform);
        cptrPrises = (cptrPrises+1)%prises.Length;
        fil.Remonter();
    }

    // Start is called before the first frame update
    void Start()
    {
        appats = prises.Length;
    }

    // Update is called once per frame
    void Update()
    {
        
    }
}
