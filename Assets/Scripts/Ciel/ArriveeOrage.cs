using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class ArriveeOrage : MonoBehaviour
{
    [SerializeField] private Transform nuagesOrage;
    [SerializeField] private Transform nuagesCiel;
    [SerializeField] private Vector3 departOrage = new Vector3(-990, 0, 990);
    [SerializeField] private float vitesse = 25;
    [SerializeField] private bool enCours=false;


    [ContextMenu("Declencher")]
    public void Declencher()
    {
        enCours=true;
        nuagesOrage.gameObject.SetActive(true);
    }
    // Start is called before the first frame update
    void Start()
    {
        nuagesOrage.position = departOrage;
    }

    // Update is called once per frame
    void Update()
    {
        if (enCours)
        {
            nuagesOrage.position=Vector3.MoveTowards(nuagesOrage.position, Vector3.zero, vitesse * Time.deltaTime);
            nuagesCiel.position = Vector3.MoveTowards(nuagesCiel.position, -departOrage, vitesse * Time.deltaTime);
            if( nuagesOrage.position== Vector3.zero)
            {
                nuagesCiel.gameObject.SetActive(false);
                enCours=false;
            }
        }
        
    }
}
