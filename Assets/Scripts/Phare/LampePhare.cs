using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class LampePhare : MonoBehaviour
{
    [SerializeField] private GameObject faisceau;
    [SerializeField] private Renderer lampe;
    [SerializeField] private float secondesParTour =8.0f;
    [SerializeField] private bool allume = false;

    [ColorUsage(true, true)]
    [SerializeField] private Color  Couleur;
   
    [ContextMenu("Allumer")]
    public void Allumer()
    {
        faisceau.SetActive(true);
        lampe.material.SetColor("_EmissionColor", Couleur);
        allume=true;
    }
    // Start is called before the first frame update
    void Start()
    {
        faisceau.SetActive(false);
        lampe.material.SetColor("_EmissionColor", Color.black);
    }


    // Update is called once per frame
    void Update()
    {
        if (allume)
        {
            float vitesse = 360/secondesParTour;
            faisceau.transform.Rotate(0, vitesse * Time.deltaTime, 0);
        }
    }
}
