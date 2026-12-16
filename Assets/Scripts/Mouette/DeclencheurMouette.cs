using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class DeclencheurMouette : MonoBehaviour
{
    [SerializeField] private Animator animMouette;
    [SerializeField] private AmpouleGresille ampoule;
    private bool dejaEnvolee=false; 


    public void OnTriggerEnter(Collider other)
    {
        Debug.Log("Entre dans la zone : " + other.name + " / tag : " + other.tag);
        if (other.CompareTag("Porte") && dejaEnvolee==false)
        {
            dejaEnvolee=true;
            animMouette.SetTrigger("Envol");
            ampoule.Crise();
        }
    }
}
