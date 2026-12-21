using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class SuivreJoueur : MonoBehaviour
{
    [SerializeField] private Transform cible;

    // Update is called once per frame
    void LateUpdate()
    {
        transform.position = cible.position;
    }
}
